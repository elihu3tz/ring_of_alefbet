import zlib

TRUTH_MASK = 0x1F00
NOT_MASK = 0xE0FF

TRUTH_LUT = bytes((TRUTH_MASK >> i) & 1 for i in range(16))
NOT_BOOL_LUT = bytes((NOT_MASK >> i) & 1 for i in range(16))

def boolean(value):
    return TRUTH_LUT[value]

def not_boolean(value):
    return NOT_BOOL_LUT[value]

def partition(data, size=256):
    return tuple(
        zlib.compress(data[i:i + size], level=0)
        for i in range(0, len(data), size)
    )
