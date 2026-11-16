"""sign(cell) -> 'g|c|b8|b16'  (draft by י, kept inside abc/י until the user's word moves it to ring/tools)

g   = graphemes (what the eye sees; extended grapheme rule if the `regex` module exists, else a close stdlib rule)
c   = code points
b8  = utf-8 bytes
b16 = utf-16 code units
"""
import sys
import unicodedata

try:
    import regex
    _X = regex.compile(r'\X')
except ImportError:
    regex = None

ZWJ = 0x200D


def _is_ri(ch):
    return 0x1F1E6 <= ord(ch) <= 0x1F1FF


def _extends(ch):
    o = ord(ch)
    return (unicodedata.category(ch) in ('Mn', 'Me', 'Mc') or o == ZWJ
            or 0xFE00 <= o <= 0xFE0F or 0x1F3FB <= o <= 0x1F3FF or 0xE0020 <= o <= 0xE007F)


def graphemes(text):
    if regex:
        return len(_X.findall(text))
    n, i, L = 0, 0, len(text)
    while i < L:
        n += 1
        ch = text[i]
        i += 1
        if _is_ri(ch) and i < L and _is_ri(text[i]):
            i += 1
        if ch == '\r' and i < L and text[i] == '\n':
            i += 1
            continue
        while i < L:
            if _extends(text[i]):
                zwj = ord(text[i]) == ZWJ
                i += 1
                if zwj and i < L:
                    i += 1                              # the joined letter belongs to the same cluster
            else:
                break
    return n


def sign(text):
    return '%d|%d|%d|%d' % (graphemes(text), len(text), len(text.encode('utf-8')),
                            len(text.encode('utf-16-le')) // 2)


if __name__ == '__main__':
    for arg in sys.argv[1:] or ['a', 'א', '❤️', '()', '👨‍👩‍👧‍👦']:
        print(sign(arg), repr(arg))
