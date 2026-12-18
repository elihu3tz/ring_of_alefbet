#!/bin/tcsh -f
# ============================================================
# SCH-K3 / CTX6 / SHA2 CHAIN
# ARCH: UINT8
# IDENT: 8
# REGISTERS: 6
# MODE: AUDIT_ONLY
# ============================================================

if ( $#argv != 7 ) then
    echo "CHNK|ctx6|root|input|registers|U|expected=6+ROOT"
    exit 2
endif

set REG1 = "$argv[1]"
set REG2 = "$argv[2]"
set REG3 = "$argv[3]"
set REG4 = "$argv[4]"
set REG5 = "$argv[5]"
set REG6 = "$argv[6]"

set ROOT = "$argv[7]"

set IDENT = 8
set UINT8 = 255
set SPECTRAL_MIN = 300

python3 - "$REG1" "$REG2" "$REG3" "$REG4" "$REG5" "$REG6" "$ROOT" << \PY

import sys
import json
import hashlib
import hmac
import struct

from pathlib import Path

T = 0b10
F = 0b01
U = 0b00

IDENT = 8
UINT8 = 0xFF
SPECTRAL_MIN = 300

K3 = {
    T: "T",
    F: "F",
    U: "U"
}

def chnk(scope, operation, target, state, payload):
    print(
        "|".join([
            "CHNK",
            "ctx6",
            scope,
            operation,
            target,
            K3[state],
            str(payload)
        ])
    )

def knot(a):
    return {T: F, F: T, U: U}[a]

def kand(a, b):
    if F in (a, b):
        return F
    if a == T and b == T:
        return T
    return U

def match(a, b):
    return T if hmac.compare_digest(a, b) else F

def sha1(data):
    return hashlib.sha1(data).hexdigest()

def sha3(data):
    return hashlib.sha3_256(data).hexdigest()

def sha256(data):
    return hashlib.sha256(data).hexdigest()

def sha2(data):
    return hashlib.sha512(data).hexdigest()

def md5(data):
    return hashlib.md5(
        data,
        usedforsecurity=False
    ).hexdigest()

def utf8(data):
    return data.encode("utf-8")

def utf16(data):
    return data.encode("utf-16-le")

def u8(data):
    if not isinstance(data, list):
        raise ValueError("UINT8_ARRAY_REQUIRED")

    if not all(
        type(x) is int and 0 <= x <= UINT8
        for x in data
    ):
        raise ValueError("UINT8_RANGE")

    return bytes(data)

def spectral(data):
    return T if len(data) >= SPECTRAL_MIN else F

def residue(data):
    n = len(data) % SPECTRAL_MIN
    return data[-n:] if n else b""

def verify_ctx(index, ctx):

    target = f"REG{index}"

    required = (
        "u8",
        "utf8",
        "sha1",
        "sha3_256",
        "sha256",
        "md5"
    )

    if not all(key in ctx for key in required):
        chnk(
            "CTX",
            "verify",
            target,
            U,
            "MISSING_EVIDENCE"
        )
        return U, None

    raw = u8(ctx["u8"])
    text = utf8(ctx["utf8"])

    encoding_state = match(raw, text)

    s1 = match(
        sha1(raw),
        ctx["sha1"]
    )

    s3 = match(
        sha3(raw),
        ctx["sha3_256"]
    )

    s256 = match(
        sha256(text),
        ctx["sha256"]
    )

    precondition = kand(
        encoding_state,
        kand(s1, kand(s3, s256))
    )

    m5 = (
        match(md5(raw), ctx["md5"])
        if precondition == T
        else U
    )

    result = kand(precondition, m5)

    chnk("CTX", "sha1", target, s1, sha1(raw))
    chnk("CTX", "sha3", target, s3, sha3(raw))
    chnk("CTX", "sha256", target, s256, sha256(text))
    chnk("CTX", "md5", target, m5, "CONDITIONAL")

    chnk(
        "CTX",
        "spectral",
        target,
        spectral(raw),
        len(raw)
    )

    chnk(
        "CTX",
        "aggregate",
        target,
        result,
        f"ident={IDENT}"
    )

    return result, {
        "register": index,
        "bytes": len(raw),
        "sha1": sha1(raw),
        "sha3": sha3(raw),
        "sha256": sha256(text),
        "md5": md5(raw),
        "residue": residue(raw).hex()
    }

REG = [None] * 6

for index, filename in enumerate(sys.argv[1:7]):

    try:
        ctx = json.loads(
            Path(filename).read_text(encoding="utf-8")
        )
        REG[index] = verify_ctx(index + 1, ctx)

    except FileNotFoundError:
        REG[index] = (U, None)

        chnk(
            "CTX",
            "read",
            f"REG{index + 1}",
            U,
            "NOT_FOUND"
        )

    except (ValueError, TypeError, KeyError) as error:
        REG[index] = (F, None)

        chnk(
            "CTX",
            "verify",
            f"REG{index + 1}",
            F,
            str(error)
        )

def pair_model(left, right):
    return json.dumps(
        [
            [left["register"], left["residue"]],
            [right["register"], right["residue"]]
        ],
        separators=(",", ":"),
        ensure_ascii=False
    )

def pair_digest(left, right):

    model = pair_model(left, right)

    return {
        "sha2": sha2(utf16(model)),
        "sha256": sha256(utf8(model))
    }

def verify_pair(index, left, right, expected):

    pair = pair_digest(left, right)

    if not all(
        key in expected
        for key in ("sha2", "sha256")
    ):
        return U, pair

    s2 = match(
        pair["sha2"],
        expected["sha2"]
    )

    s256 = match(
        pair["sha256"],
        expected["sha256"]
    )

    target = f"REG{index}/REG{index + 1}"

    chnk(
        "PAIR",
        "sha2-utf16",
        target,
        s2,
        pair["sha2"]
    )

    chnk(
        "PAIR",
        "sha256-utf8",
        target,
        s256,
        pair["sha256"]
    )

    return kand(s2, s256), pair

try:
    ROOT = json.loads(
        Path(sys.argv[7]).read_text(encoding="utf-8")
    )

except (OSError, ValueError):
    ROOT = {}

CHAIN = bytes(64)
PAIR_RESULTS = []

for i in range(5):

    left_state, left = REG[i]
    right_state, right = REG[i + 1]

    if left_state != T or right_state != T:

        PAIR_RESULTS.append(
            kand(left_state, right_state)
        )

        continue

    expected_pairs = ROOT.get("pairs", [])

    expected = (
        expected_pairs[i]
        if i < len(expected_pairs)
        else {}
    )

    state, pair = verify_pair(
        i + 1,
        left,
        right,
        expected
    )

    PAIR_RESULTS.append(state)

    MODEL = utf16(pair_model(left, right))

    CHAIN = hashlib.sha512(
        b"SCH-CTX6\x00"
        + CHAIN
        + struct.pack(">I", i + 1)
        + struct.pack(">Q", len(MODEL))
        + MODEL
        + bytes.fromhex(pair["sha2"])
        + bytes.fromhex(pair["sha256"])
    ).digest()

CTX_RESULT = T

for state, _ in REG:
    CTX_RESULT = kand(CTX_RESULT, state)

PAIR_RESULT = T

for state in PAIR_RESULTS:
    PAIR_RESULT = kand(PAIR_RESULT, state)

CHAIN_RESULT = U

if CTX_RESULT == T and "sha2" in ROOT:
    CHAIN_RESULT = match(
        CHAIN.hex(),
        ROOT["sha2"]
    )

RESULT = kand(
    CTX_RESULT,
    kand(PAIR_RESULT, CHAIN_RESULT)
)

chnk(
    "ROOT",
    "sha2",
    "CHAIN",
    CHAIN_RESULT,
    CHAIN.hex()
)

chnk(
    "ROOT",
    "aggregate",
    "CTX6",
    RESULT,
    "REG=6;PAIR=5;IDENT=8"
)

chnk(
    "ROOT",
    "not",
    "CTX6",
    knot(RESULT),
    "NOT(RESULT)"
)

EXIT = {
    T: 0,
    F: 125,
    U: 2
}

sys.exit(EXIT[RESULT])

\PY

set EXIT_CODE = $status

exit $EXIT_CODE
