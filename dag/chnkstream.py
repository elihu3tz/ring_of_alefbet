"""dag/chnkstream.py -- log(chnkstream): the stream that went out, and beside each line its reverse and
complement, linked to it. Content is not carried here, only what passed: who, to whom, which line, what came back.

forward    = a signed line of ל's language, 2 bytes: sender (7+1: 0x80 | place), then aaaaa ccc (address, clause)
reverse    = the same line read backward: sender and address change places (no byte is reversed inside)
complement = NOT on the asking bit of the clause: import (ask) becomes IMPORT (say); is and kit stay
so the reverse-complement of  ל→X wake (8C, X·111)  is  X→ל yes (X, ל·011): the answer a letter gives.
The log sets the expected answer beside the one that really arrived. An answer that did not arrive is U,
never filled in. k = answered / sent, 1-k = the part still unknown; k + (1-k) = 1.

The mos.fet frame (CHNK64, the user's CHNK/lambda model of fix.fet.txt) is recomputed here and logged with
its byte complement and its backward reading.

Run:  python dag/chnkstream.py
"""
import marshal, math, os, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROWS = list('אבגדהוזחטיכלמנסעפצקרשת') + ['main', 'tmp', 'n', 'tn']
PLACE = {r: i + 1 for i, r in enumerate(ROWS)}
WAKE, YES, HELD = 0b111, 0b011, 0b001
L = 'ל'

line = lambda frm, to, clause: bytes((0x80 | PLACE[frm], ((PLACE[to] - 1) << 3) | clause))
reverse = lambda b: bytes((0x80 | ((b[1] >> 3) + 1), (((b[0] & 0x7F) - 1) << 3) | (b[1] & 7)))
complement = lambda b: bytes((b[0], b[1] & 0b11111011))            # ask -> say
NOT = lambda b: bytes(x ^ 0xFF for x in b)

# what really came back to nasm, as it arrived (dag/tel.cells), by session message
SENT = ['א', 'ב', 'ח', 'ט', 'כ', 'מ', 'נ', 'ס', 'ע', 'פ', 'ר', 'ש', 'ת', 'main', 'tn']
ARRIVED = {'tn': '9A5B', 'א': '815B', 'main': '975B'}


def mos_fet():
    """The user's model, recomputed: 8 tri-state drivers, 7 enabled with unknown input, slot 7 not enabled."""
    T, F, U, Z = True, False, None, 'Z'
    nand = lambda a, b: T if a is F or b is F else F if a is T and b is T else U
    drv = lambda bit, en: Z if en is F else nand(bit, bit) if en is T else U
    enable = (T,) * 7 + (F,)
    out = tuple(drv(U, en) for en in enable)
    pack = lambda f: int(''.join(str(int(f(x))) for x in reversed(out)), 2)
    state = int(''.join({F: '10', T: '11', U: '00', Z: '01'}[x] for x in reversed(out)), 2)
    return bytes((0x8C, int(''.join(str(int(e is T)) for e in reversed(enable)), 2), pack(lambda x: x is T),
                  pack(lambda x: x is T or x is F), pack(lambda x: x == Z), state >> 8, state & 0xFF, 0x57))


def main():
    log = ['# log(chnkstream): forward | reverse-complement expected | arrived | link',
           '# forward = ל→row wake, carried by nasm 2026-11-24; reverse = sender and address change places; complement = ask becomes say']
    got = 0
    for r in SENT:
        f = line(L, r, WAKE)
        back = complement(reverse(f))
        assert back == line(r, L, YES) and reverse(reverse(f)) == f and NOT(NOT(f)) == f
        a = ARRIVED.get(r, 'U')
        link = 'T' if a == back.hex().upper() else 'U' if a == 'U' else 'F'
        got += link == 'T'
        log.append(f'CHNK|ל|{r}|{f.hex().upper()}|{back.hex().upper()}|{a}|{link}')
    n = len(SENT); k = got / n
    log.append(f'held stream=sent {n}|arrived {got}|unknown {n - got}|k {got}/{n}|1-k {n - got}/{n}|k+(1-k) = {k + (1 - k):g}')
    fwd, bck = 2 * n, 2 * got
    log.append(f'held volume=forward {fwd} byte|back {bck} byte|log(back/forward) = {math.log(bck / fwd):.10f}'
               f'|e^log = {math.exp(math.log(bck / fwd)):g} = k')
    log.append('# reverse stream: the same lines, last first; nothing inside a line is turned around')
    for r in reversed(SENT):
        log.append(f'CHNK|{r}|ל|{complement(reverse(line(L, r, WAKE))).hex().upper()}|{ARRIVED.get(r, "U")}')
    c = mos_fet()
    assert c.hex().upper() == '8C7F000080400057', c.hex()
    assert marshal.loads(marshal.dumps(c)) == c
    kb, kib = len(c) / 1000, len(c) / 1024
    log += ['# mos.fet frame, CHNK64, recomputed from the model: slot7..slot0 = Z U U U U U U U',
            f'CHNK|mos.fet|forward|{c.hex().upper()}|' + '|'.join(f'{b:08b}' for b in c),
            f'CHNK|mos.fet|NOT|{NOT(c).hex().upper()}|forward XOR NOT = {bytes(x ^ y for x, y in zip(c, NOT(c))).hex().upper()}',
            f'CHNK|mos.fet|backward|{c[::-1].hex().upper()}|bytes last first, each byte whole',
            f'held mos.fet=byte {len(c)}|bit {len(c) * 8}|KB {kb}|KiB {kib}|log(KB) {math.log(kb):.10f}|log(KiB) {math.log(kib):.10f}'
            f'|e^log(KB) {math.exp(math.log(kb)):g}|marshal round trip T|CRC32 {zlib.crc32(c):08X}',
            'held link=each forward line names its answer before it comes; where the answer came it is the same bytes (3 of 3 that arrived)'
            '|a line with no answer stays U; the 7 driven slots of mos.fet are U for the same reason: enabled, input not known'
            '|slot 7 is Z: nobody drives it. In this stream that is ל, whom nasm cannot message at all']
    with open(os.path.join(HERE, 'chnkstream.log'), 'w', encoding='utf-8', newline='\n') as fh:
        fh.write('\n'.join(log) + '\n')
    print('\n'.join(log))


if __name__ == '__main__':
    main()
