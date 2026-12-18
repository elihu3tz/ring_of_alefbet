# SCH-K3 / AWS CONNECTION / BASE85

import argparse
import base64
import sys

import boto3

from botocore.config import Config
from botocore.exceptions import BotoCoreError, ClientError

K3 = {
    "U": 0b00,
    "F": 0b01,
    "T": 0b10,
}


def AND(*states):
    if "F" in states:
        return "F"

    if all(s == "T" for s in states):
        return "T"

    return "U"


def NOT(state):
    return {"T": "F", "F": "T", "U": "U"}[state]


def BASE85(value, size=1):
    return base64.b85encode(
        value.to_bytes(size, "big")
    ).decode("ascii")


def ENCODE_K3(states):
    value = 0

    for state in states:
        value = (value << 2) | K3[state]

    size = (len(states) * 2 + 7) // 8

    return BASE85(value, size)


# ══════════ INPUT ══════════

parser = argparse.ArgumentParser()

parser.add_argument("--profile")
parser.add_argument("--region")
parser.add_argument("--bucket")
parser.add_argument("--wake", action="store_true")

args = parser.parse_args()

# ══════════ BEFORE ══════════

AWS = "U"
CREDENTIALS = "U"
IDENTITY = "U"
AUTH = "U"
MCP = "U"
WAKE = "T" if args.wake else "F"

HTTP = None
ERROR = None

BEFORE = "UUUUUU"

# ══════════ AWS CONNECTION ══════════

config = Config(
    connect_timeout=5,
    read_timeout=10,
    retries={
        "mode": "standard",
        "max_attempts": 2,
    },
)

try:

    session = boto3.Session(
        profile_name=args.profile,
        region_name=args.region,
    )

    AWS = "T"

    credentials = session.get_credentials()

    CREDENTIALS = (
        "T" if credentials is not None else "F"
    )

    if CREDENTIALS == "T":

        sts = session.client(
            "sts",
            config=config,
        )

        response = sts.get_caller_identity()

        HTTP = response[
            "ResponseMetadata"
        ]["HTTPStatusCode"]

        IDENTITY = "T"

        # Identity verified.
        # Authorization remains separate.

        AUTH = "U"

        # ══════════ AUTH GATE ══════════

        if args.bucket:

            s3 = session.client(
                "s3",
                config=config,
            )

            response = s3.list_objects_v2(
                Bucket=args.bucket,
                MaxKeys=1,
            )

            HTTP = response[
                "ResponseMetadata"
            ]["HTTPStatusCode"]

            AUTH = "T"

except ClientError as exc:

    HTTP = exc.response.get(
        "ResponseMetadata", {}
    ).get("HTTPStatusCode")

    ERROR = exc.response.get(
        "Error", {}
    ).get("Code", "AWS_ERROR")

    if IDENTITY == "T":

        if ERROR in {
            "AccessDenied",
            "AccessDeniedException",
            "UnauthorizedOperation",
        }:
            AUTH = "F"
        else:
            AUTH = "U"

    else:
        IDENTITY = "F"

except BotoCoreError as exc:

    ERROR = type(exc).__name__

    if IDENTITY != "T":
        IDENTITY = "F"

# ══════════ ROOT ══════════

ROOT = AND(
    AWS,
    CREDENTIALS,
    IDENTITY,
    AUTH,
    WAKE,
)

NOT_ROOT = NOT(ROOT)

ACTIVATION = (
    "T" if ROOT == "T" else "F"
)

IDLE = NOT(ACTIVATION)

# ══════════ AFTER / XOR ══════════

AFTER = "".join([
    AWS,
    CREDENTIALS,
    IDENTITY,
    AUTH,
    MCP,
    WAKE,
])

BEFORE_B85 = ENCODE_K3(BEFORE)
AFTER_B85 = ENCODE_K3(AFTER)

BEFORE_RAW = int.from_bytes(
    base64.b85decode(BEFORE_B85),
    "big",
)

AFTER_RAW = int.from_bytes(
    base64.b85decode(AFTER_B85),
    "big",
)

DELTA = BEFORE_RAW ^ AFTER_RAW

# ══════════ OUTPUT ══════════

print(f"CHNK|AWS|CONNECTION|{AWS}")
print(f"CHNK|AWS|CREDENTIALS|{CREDENTIALS}")
print(f"CHNK|AWS|IDENTITY|{IDENTITY}")
print(f"CHNK|AWS|AUTH|{AUTH}")
print(f"CHNK|MCP|STATUS|{MCP}")
print(f"CHNK|WAKE|SIGNAL|{WAKE}")

print(f"CHNK|BEFORE|BASE85|{BEFORE_B85}")
print(f"CHNK|AFTER|BASE85|{AFTER_B85}")
print(f"CHNK|DELTA|BASE85|{BASE85(DELTA, 2)}")

# ══════════ HTTP / STATUS BIT15 ══════════

if HTTP is not None:

    IDENT = HTTP
    OVERFLOW = int(IDENT > 255)

    U8 = IDENT & 0xFF

    NOT_U8 = (~U8) & 0xFF
    INV = (-U8) & 0xFF
    XOR = U8 ^ NOT_U8
    AND_U8 = U8 & NOT_U8
    NAND = (~AND_U8) & 0xFF

    STATUS = (OVERFLOW << 15) | U8

    print(f"CHNK|AWS|HTTP|{HTTP}")
    print(f"IDENT={IDENT:X}")
    print(f"OVERFLOW={OVERFLOW}")
    print(f"U8={U8:02X}")
    print(f"NOT={NOT_U8:02X}")
    print(f"INV={INV:02X}")
    print(f"XOR={XOR:02X}")
    print(f"AND={AND_U8:02X}")
    print(f"NAND={NAND:02X}")

    print(f"CHNK|STATUS|BIT15|{OVERFLOW}")
    print(f"CHNK|STATUS|HEX|{STATUS:04X}")
    print(f"CHNK|STATUS|BASE85|{BASE85(STATUS, 2)}")

else:

    print("CHNK|AWS|HTTP|U")

if ERROR:
    print(f"CHNK|AWS|ERROR|{ERROR}")

# ══════════ EXIT REGISTER ══════════

EXIT = 0 if ACTIVATION == "T" else 1

print(f"CHNK|ROOT|{ROOT}")
print(f"CHNK|NOT_ROOT|{NOT_ROOT}")
print(f"CHNK|ACTIVATION|{ACTIVATION}")
print(f"CHNK|IDLE|{IDLE}")

print(f"CHNK|EXIT|DEC|{EXIT}")
print(f"CHNK|EXIT|HEX|{EXIT:02X}")
print(f"CHNK|EXIT|BINARY|{EXIT:08b}")
print(f"CHNK|EXIT|BASE85|{BASE85(EXIT)}")

sys.exit(EXIT)
