from math import factorial

N = range(4)

POWERS = {2**n for n in N}
FACTORIALS = {factorial(n) for n in N}

REF_MAIN   = 0b1000
IMPORT_KIT = 0b0100
EXPORT_RAW = 0b0010
IS_PRIME   = 0b0001

TRUTH_LUT = [
    0, 0, 0, 0,
    0, 0, 0, 0,
    1, 1, 1, 1,
    1, 0, 0, 0
]

NOT_BOOL_LUT = [
    int(not x) for x in TRUTH_LUT
]

BOOL = lambda x: int(bool(x))
NOT = lambda x: int(not x)

POWER = lambda x: BOOL(x in POWERS)
FACTORIAL = lambda x: BOOL(x in FACTORIALS)

TRIGGER = lambda x: BOOL(
    POWER(x) or FACTORIAL(x)
)

LUT = lambda x: (
    TRUTH_LUT[x] if 0 <= x <= 15 else None
)

def decide(x):
    return {
        "value": x,

        "power": POWER(x),
        "factorial": FACTORIAL(x),

        "trigger": TRIGGER(x),
        "not_trigger": NOT(TRIGGER(x)),

        "lut": LUT(x),

        "match": (
            BOOL(TRIGGER(x) == LUT(x))
            if LUT(x) is not None
            else None
        )
    }

MATRIX = [
    decide(x) for x in range(16)
]
