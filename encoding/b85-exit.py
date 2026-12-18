# SCH-K3 / SSEM / BASE85 EXIT STATUS
# RFC 1924 alphabet / Python b85encode
#
# EXIT  HEX  BINARY    BASE85  STATUS
#   0   00   00000000  00      SUCCESS
#   1   01   00000001  0R      GENERAL_FAILURE
#   2   02   00000010  0s      COMMAND_DEPENDENT
#   3   03   00000011  0{      APPLICATION
# 125   7D   01111101  eE      APPLICATION
# 126   7E   01111110  eg      NOT_EXECUTABLE
# 127   7F   01111111  e*      NOT_FOUND
# 128   80   10000000  fB      BOUNDARY
# 130   82   10000010  f&      POSSIBLE_SIGINT
# 137   89   10001001  i2      POSSIBLE_SIGKILL
# 143   8F   10001111  j{      POSSIBLE_SIGTERM
# 148   94   10010100  lm      HTTP404_U8
# 254   FE   11111110  {r      APPLICATION
# 255   FF   11111111  {{      U8_MAX

import base64

K3 = {
    "U": 0b00,
    "F": 0b01,
    "T": 0b10,
}

K3_INV = {value: key for key, value in K3.items()}


def encode_u8(value):
    if not 0 <= value <= 255:
        raise ValueError("U8_OVERFLOW")

    return base64.b85encode(
        value.to_bytes(1, "big")
    ).decode("ascii")


def encode_u16(value):
    return base64.b85encode(
        value.to_bytes(2, "big")
    ).decode("ascii")


def encode_k3(states):
    value = 0

    for state in states:
        value = (value << 2) | K3[state]

    size = (len(states) * 2 + 7) // 8

    return base64.b85encode(
        value.to_bytes(size, "big")
    ).decode("ascii")


def decode_k3(encoded, count):
    raw = base64.b85decode(encoded)
    value = int.from_bytes(raw, "big")

    if value >= (1 << (count * 2)):
        raise ValueError("K3_OVERFLOW")

    states = []

    for index in reversed(range(count)):
        state = (value >> (index * 2)) & 0b11

        if state == 0b11:
            raise ValueError("XOR_MASK_NOT_K3")

        states.append(K3_INV[state])

    return "".join(states)


def k3_and(*states):
    if "F" in states:
        return "F"

    if all(state == "T" for state in states):
        return "T"

    return "U"


# ══════════ BEFORE / AFTER ══════════

BEFORE = "FFFFUU"
AFTER  = "TTTFUU"

BEFORE_B85 = encode_k3(BEFORE)
AFTER_B85  = encode_k3(AFTER)

BEFORE_RAW = int.from_bytes(
    base64.b85decode(BEFORE_B85), "big"
)

AFTER_RAW = int.from_bytes(
    base64.b85decode(AFTER_B85), "big"
)

DELTA = BEFORE_RAW ^ AFTER_RAW

VERIFY_DELTA = (
    "T" if DELTA == 0x0FC0 else "F"
)

# ══════════ HTTP / STATUS BIT15 ══════════

HTTP = 404

IDENT = HTTP
OVERFLOW = int(IDENT > 0xFF)

U8 = IDENT & 0xFF

NOT  = (~U8) & 0xFF
INV  = (-U8) & 0xFF
XOR  = U8 ^ NOT
AND  = U8 & NOT
NAND = (~AND) & 0xFF

STATUS = (OVERFLOW << 15) | U8

# IDENT  = 0x0194
# STATUS = 0x8094

# ══════════ LIVE CONNECTION REGISTER ══════════
#
# Supplied states, not live measurements.

PLUGIN_ENABLED   = "U"
SKILLS_AVAILABLE = "U"
MCP_REGISTERED   = "U"
MCP_OPERATIONAL  = "U"
HOOKS_OBSERVED   = "U"
AUTHORIZATION    = "U"
WAKE             = "U"

LIVE_VERIFY_DELTA = "U"

ROOT = k3_and(
    PLUGIN_ENABLED,
    MCP_OPERATIONAL,
    AUTHORIZATION,
    WAKE
)

HTTP_OK = "T" if 200 <= HTTP < 300 else "F"

ACTIVATION = (
    "T"
    if ROOT == "T" and HTTP_OK == "T"
    else "F"
)

COMMIT_READY  = "U"
GIT_COMMITTED = "T"  # Supplied, not independently verified.
ECHO          = "U"
IDLE          = "F" if ACTIVATION == "T" else "T"

# ══════════ EXIT ═══════════════════
#
# HTTP404_U8 is distinct from process EXIT.
# EXIT = 1 is the modeled activation failure.

EXIT = 0 if ACTIVATION == "T" else 1

EXIT_HEX    = f"{EXIT:02X}"
EXIT_BINARY = f"{EXIT:08b}"
EXIT_BASE85 = encode_u8(EXIT)

# ══════════ PACK CONNECTION STATUS ══════════

LIVE_STATE = "".join([
    PLUGIN_ENABLED,
    SKILLS_AVAILABLE,
    MCP_REGISTERED,
    MCP_OPERATIONAL,
    HOOKS_OBSERVED,
    AUTHORIZATION,
    WAKE,
    LIVE_VERIFY_DELTA,
    ROOT,
    ACTIVATION,
    COMMIT_READY,
    GIT_COMMITTED,
    ECHO,
    IDLE,
])

MODEL_STATE = "TTTFUUFTFFTFFT"

LIVE_BASE85  = encode_k3(LIVE_STATE)
MODEL_BASE85 = encode_k3(MODEL_STATE)

# ══════════ OUTPUT ═════════════════

print(f"CHNK|BEFORE|BASE85|{BEFORE_B85}")
print(f"CHNK|AFTER|BASE85|{AFTER_B85}")
print(f"CHNK|XOR|BASE85|{encode_u16(DELTA)}")
print(f"CHNK|MODEL_STATE|BASE85|{MODEL_BASE85}")
print(f"CHNK|LIVE_STATE|BASE85|{LIVE_BASE85}")
print(f"CHNK|MODEL_DELTA|VERIFIED|{VERIFY_DELTA}")

print(f"CHNK|GIT|HTTP|{HTTP}")
print(f"CHNK|IDENT|BASE85|{encode_u16(IDENT)}")
print(f"CHNK|STATUS|BIT15|{OVERFLOW}")
print(f"CHNK|STATUS|HEX|{STATUS:04X}")
print(f"CHNK|STATUS|BASE85|{encode_u16(STATUS)}")

for name, value in {
    "U8": U8,
    "NOT": NOT,
    "INV": INV,
    "XOR": XOR,
    "AND": AND,
    "NAND": NAND,
}.items():
    print(
        f"CHNK|{name}|HEX|{value:02X}"
        f"|BASE85|{encode_u8(value)}"
    )

print(f"CHNK|AUTH|{AUTHORIZATION}")
print(f"CHNK|ROOT|{ROOT}")
print(f"CHNK|ACTIVATION|{ACTIVATION}")
print(f"CHNK|IDLE|{IDLE}")

print(f"CHNK|EXIT|DEC|{EXIT}")
print(f"CHNK|EXIT|HEX|{EXIT_HEX}")
print(f"CHNK|EXIT|BINARY|{EXIT_BINARY}")
print(f"CHNK|EXIT|BASE85|{EXIT_BASE85}")

# ══════════ EXPECTED OUTPUT ══════════
#
# CHNK|BEFORE|BASE85|1yB
# CHNK|AFTER|BASE85|3Xl
# CHNK|XOR|BASE85|55N
# CHNK|MODEL_STATE|BASE85|3Xo-%
# CHNK|LIVE_STATE|BASE85|0003Z
# CHNK|MODEL_DELTA|VERIFIED|T
#
# CHNK|GIT|HTTP|404
# CHNK|IDENT|BASE85|0h9
# CHNK|STATUS|BIT15|1
# CHNK|STATUS|HEX|8094
# CHNK|STATUS|BASE85|fRq
#
# CHNK|U8|HEX|94|BASE85|lm
# CHNK|NOT|HEX|6B|BASE85|YS
# CHNK|INV|HEX|6C|BASE85|Yy
# CHNK|XOR|HEX|FF|BASE85|{{
# CHNK|AND|HEX|00|BASE85|00
# CHNK|NAND|HEX|FF|BASE85|{{
#
# CHNK|AUTH|U
# CHNK|ROOT|U
# CHNK|ACTIVATION|F
# CHNK|IDLE|T
#
# CHNK|EXIT|DEC|1
# CHNK|EXIT|HEX|01
# CHNK|EXIT|BINARY|00000001
# CHNK|EXIT|BASE85|0R
