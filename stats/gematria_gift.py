"""stats/gematria_gift.py -- gif wrapped in a gift envelope, kept as std.

gift  = registry id 39, "תבנית שאלות": the GIFT question format (one question per block, the right answer after =).
gif   = a u8[] written as gematria numerals (stats/gematria_gif.py); registry id 38 names GIF an image envelope,
        so here the gif never travels bare: it is always the answer inside a gift.
One block per u8[]:   ::<title>::<hex of the bytes> {=<gif>}
        the question is the bytes, the right answer is their gematria; a checker answers by decoding the gif
        and comparing with the hex (T), or refusing it (F).
std   = the first line, a GIFT comment, in the form the ring's cells already use:
        // std <from>→<to> | ctx <session> | reg <commit> | std <n> lines · <first 7 of the git blob sha1 of those lines>
        It keeps the envelope: unwrap refuses a file whose line count or hash differs from its std line.

Run:  python stats/gematria_gift.py                     (writes stats/notexec.gift and checks it)
      python stats/gematria_gift.py check <file.gift>
"""
import hashlib, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gematria_gif as G

SPECIAL = '~=#{}:'


def esc(s):
    return ''.join('\\' + c if c in SPECIAL or c == '\\' else c for c in s)


def blob7(text):
    b = text.encode('utf-8')
    return hashlib.sha1(b'blob %d\0' % len(b) + b).hexdigest()[:7]


def wrap(items, frm, to, ctx, reg):
    """items: [(title, bytes)] -> the gift text, std line first."""
    body = ''.join('::%s::%s {=%s}\n\n' % (esc(t), bytes(d).hex().upper() or '-', esc(G.encode(d))) for t, d in items)
    n = body.count('\n')
    return '// std %s→%s | ctx %s | reg %s | std %d lines · %s\n' % (frm, to, ctx, reg, n, blob7(body)) + body


def unwrap(text):
    """-> (std fields, [(title, bytes)]); raises ValueError when the std line or a gif does not hold."""
    head, _, body = text.partition('\n')
    m = re.fullmatch(r'// std (\S+)→(\S+) \| ctx (\S+) \| reg (\S+) \| std (\d+) lines · ([0-9a-f]{7})', head)
    if not m:
        raise ValueError('no std line')
    if int(m.group(5)) != body.count('\n') or m.group(6) != blob7(body):
        raise ValueError('std does not hold: lines or hash differ')
    items = []
    for title, hx, ans in re.findall(r'^::((?:\\.|[^:\\])*)::(\S+) \{=((?:\\.|[^}\\])*)\}$', body, re.M):
        un = lambda s: re.sub(r'\\(.)', r'\1', s)
        data = G.decode(un(ans))
        if data.hex().upper() != ('' if hx == '-' else hx):
            raise ValueError('answer is not the gematria of the question: ' + un(title))
        items.append((un(title), data))
    if len(items) != len(re.findall(r'^::', body, re.M)):
        raise ValueError('a block is not well formed')
    return dict(zip(('from', 'to', 'ctx', 'reg', 'lines', 'hash'), m.groups())), items


EXAMPLES = [('NOTEXEC', '4E4F544558454301'), ('frame I', 'E8F805'), ('frame O', '90F805'), ('IO', 'E8F80590F805'),
            ('NOR', '00F805'), ('tel 8C67: ל→מ wake', '8C67'), ('registry 38 39 = GIF GIFT', '3839')]

if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == 'check':
        std, items = unwrap(open(sys.argv[2], encoding='utf-8').read())
        print('std holds:', std, '|', len(items), 'blocks, every answer is the gematria of its question')
    else:
        text = wrap([(t, bytes.fromhex(h)) for t, h in EXAMPLES], 'nasm', 'ring',
                    'session_01Hk3NrwzVbU1ck16b9fK8G5', sys.argv[1] if len(sys.argv) > 1 else 'c56b3bd')
        path = os.path.join(HERE, 'notexec.gift')
        with open(path, 'w', encoding='utf-8', newline='\n') as f:
            f.write(text)
        std, items = unwrap(open(path, encoding='utf-8').read())
        assert [d for _, d in items] == [bytes.fromhex(h) for _, h in EXAMPLES]
        for bad in (text.replace('רל״ב', 'רל״ג', 1), text.replace('E8F805 ', 'E8F806 ', 1), text + '\n'):
            try:
                unwrap(bad); raise AssertionError('accepted a changed envelope')
            except ValueError:
                pass
        print(text, end='')
        print('checked: std holds, %d blocks round-trip, 3 changed envelopes refused' % len(items))
