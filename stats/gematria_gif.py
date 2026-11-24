"""stats/gematria_gif.py -- gif: a u8[] written as gematria. Not the image format of the same name.

One byte = one gematria numeral (0..255, at most 3 letters), numerals joined by maqaf, then | and a check:
    gif = <b0>־<b1>־...־<bn-1>|<sum of the bytes mod 256>
    0   = ׳   (geresh alone: the sum of no letters; gematria itself has no zero)
    canonical numerals only: hundreds, tens, units in falling order, gershayim before the last letter,
    15 = ט״ו and 16 = ט״ז; final letters are never produced and are refused on reading.
    the empty array = | followed by ׳
Decoding is the sum of the letters; a numeral that does not re-encode to itself is refused, so the
mapping byte <-> numeral is one to one. A 3-byte UMTX frame (VALUE, VALIDITY, LENGTH) is the case n = 3.

Run:  python stats/gematria_gif.py            (self test and examples)
      python stats/gematria_gif.py 4E4F5445   (hex -> gif)
"""
import random, sys

LETTERS = [(400, 'ת'), (300, 'ש'), (200, 'ר'), (100, 'ק'), (90, 'צ'), (80, 'פ'), (70, 'ע'), (60, 'ס'), (50, 'נ'),
           (40, 'מ'), (30, 'ל'), (20, 'כ'), (10, 'י'), (9, 'ט'), (8, 'ח'), (7, 'ז'), (6, 'ו'), (5, 'ה'), (4, 'ד'),
           (3, 'ג'), (2, 'ב'), (1, 'א')]
VALUE = {l: v for v, l in LETTERS}
ZERO, SEP, MARK, CHECK = '׳', '־', '״', '|'


def numeral(n):
    if not 0 <= n <= 255:
        raise ValueError('not a u8: %r' % n)
    if n == 0:
        return ZERO
    s, rest = '', n
    for v, l in LETTERS:
        if v >= 100 and rest >= v:
            s += l; rest -= v
    if rest in (15, 16):
        s += 'ט' + ('ו' if rest == 15 else 'ז'); rest = 0
    for v, l in LETTERS:
        if v < 100 and rest >= v:
            s += l; rest -= v
    return s if len(s) == 1 else s[:-1] + MARK + s[-1]


def number(text):
    if text == ZERO:
        return 0
    try:
        n = sum(VALUE[c] for c in text if c != MARK)
    except KeyError as e:
        raise ValueError('not a gematria letter: %s' % e)
    if n > 255 or numeral(n) != text:
        raise ValueError('not a canonical u8 numeral: %s' % text)
    return n


def encode(data):
    data = bytes(data)
    return SEP.join(numeral(b) for b in data) + CHECK + numeral(sum(data) % 256)


def decode(text):
    body, _, check = text.partition(CHECK)
    data = bytes(number(t) for t in body.split(SEP)) if body else b''
    if number(check) != sum(data) % 256:
        raise ValueError('check does not match')
    return data


def selftest():
    assert len({numeral(n) for n in range(256)}) == 256 and all(number(numeral(n)) == n for n in range(256))
    assert max(len(numeral(n).replace(MARK, '')) for n in range(256)) == 3
    rng = random.Random(0x4E4F5445)
    for n in list(range(0, 40)) + [255, 256, 1000, 4096]:
        d = bytes(rng.randrange(256) for _ in range(n))
        assert decode(encode(d)) == d
    assert decode(encode(bytes(range(256)))) == bytes(range(256))
    for bad in ('י״ה|ט״ו', 'ך|כ', 'בא|ג', 'א|ב'):          # 15 as י״ה, a final letter, rising order, wrong check
        try:
            decode(bad); raise AssertionError(bad)
        except ValueError:
            pass
    return 'self test passed: 256 numerals one to one, arrays of 0..4096 bytes round-trip, 4 bad inputs refused'


if __name__ == '__main__':
    if len(sys.argv) > 1:
        print(encode(bytes.fromhex(''.join(sys.argv[1:]))))
    else:
        print(selftest())
        for name, hx in (('NOTEXEC', '4E4F544558454301'), ('frame I', 'E8F805'), ('frame O', '90F805'),
                         ('IO', 'E8F80590F805'), ('NOR', '00F805'), ('empty', '')):
            g = encode(bytes.fromhex(hx))
            print('%-8s %-16s %s   (%d bytes as u8, %d as utf-8)' % (name, hx or '-', g, len(hx) // 2, len(g.encode())))
