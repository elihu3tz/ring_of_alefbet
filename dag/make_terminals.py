"""dag/make_terminals.py -- one terminal per letter, between the letter and the core (main), each an .eps file.

terminal = the end point where a letter meets the core. Here it is a file: terminals/<letter>.eps,
Encapsulated PostScript (EPSF-3.0), pure ASCII, one page, no fonts beyond Helvetica, no file operators.
It draws the letter, the core, and the one line between them, and carries the facts as text:
the letter's tip, main's tip, and the pair branches <letter>.main / main.<letter> (met, behind, none).

The letters connect to each other THROUGH the eps: every terminal also names the terminals of its letter's
2 neighbours (%%+ link lines, and two boxes in the drawing). An edge X→Y of the DAG is the pair of links
X.eps → Y.eps and Y.eps → X.eps. The check reads the links back out of the 27 files alone and requires that
they give exactly the 27 edges of the DAG, each named on both sides, each end a valid eps.

Like make_dag.py it reads only the remote ref list (git ls-remote); no git is opened, no letter is written.
After writing, every terminal is checked to BE eps: name ends in .eps, header %!PS-Adobe-3.0 EPSF-3.0,
a %%BoundingBox, %%EOF, ASCII only, none of the operators EPS forbids; with Ghostscript present (gs),
each one is also rendered. The result is terminals.cells.

Run:  python dag/make_terminals.py [remote]
"""
import os, re, shutil, subprocess, sys, time
import make_dag as D

OUT = os.path.join(D.HERE, 'terminals')
NAMES = dict(zip(D.LETTERS, 'alef bet gimel dalet he vav zayin het tet yod kaf lamed mem nun samekh ayin pe tsadi qof resh '
                            'shin tav final-kaf final-mem final-nun final-pe final-tsadi'.split()))
FORBIDDEN = ('banddevice clear cleardictstack copypage erasepage exitserver framedevice grestoreall initclip initgraphics '
             'initmatrix quit renderbands setglobal setpagedevice setshared startjob letter note legal a4').split()
W, H = 420, 220
EDGES = list(zip(D.LETTERS, D.LETTERS[1:])) + [(D.LETTERS[0], D.LETTERS[-1])]      # the same 27 edges as make_dag.py
NB = {l: [b if a == l else a for a, b in EDGES if l in (a, b)] for l in D.LETTERS}


def esc(s):
    return s.replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)')


def eps(letter, r):
    tip = r[letter] if letter in r else 'no branch'
    fwd, back = D.side(r, letter, 'main'), D.side(r, 'main', letter)
    state = 'met' if fwd[1] == back[1] == 'met' else 'none' if fwd[1] == back[1] == 'none' else 'one side' \
        if 'none' in (fwd[1], back[1]) else 'behind' if 'behind' in (fwd[1], back[1]) else 'met'
    dash = '[] 0 setdash' if fwd[1] == back[1] == 'met' else '[4 3] 0 setdash'
    name = NAMES[letter]
    lines = [
        '%!PS-Adobe-3.0 EPSF-3.0',
        f'%%BoundingBox: 0 0 {W} {H}',
        f'%%Title: terminal {name} (U+{ord(letter):04X}) - core (main)',
        '%%Creator: dag/make_terminals.py',
        '%%LanguageLevel: 2',
        '%%Pages: 1',
        '%%DocumentNeededResources: font Helvetica',
        '%%EndComments',
        f'%%+ letter {name} U+{ord(letter):04X} value {D.VALUE[letter]} tip {tip}',
        f'%%+ core main tip {r["main"]}',
        f'%%+ {name}.main {fwd[1]} | main.{name} {back[1]}',
        *[f'%%+ link {name}.eps U+{ord(letter):04X} -> {NAMES[n]}.eps U+{ord(n):04X}' for n in NB[letter]],
        '%%Page: 1 1',
        'gsave',
        '0 70 translate',
        '/box { 4 dict begin /h exch def /w exch def /y exch def /x exch def',
        '  newpath x y moveto w 0 rlineto 0 h rlineto w neg 0 rlineto closepath stroke end } bind def',
        '/txt { moveto show } bind def',
        '1 setlinewidth 0 setgray',
        '20 60 110 60 box',
        '290 60 110 60 box',
        f'gsave {dash} newpath 130 90 moveto 290 90 lineto stroke grestore',
        '/Helvetica findfont 14 scalefont setfont',
        f'({esc(name)}) 30 96 txt',
        '(core) 300 96 txt',
        '/Helvetica findfont 8 scalefont setfont',
        f'(U+{ord(letter):04X}  value {D.VALUE[letter]}) 30 80 txt',
        f'({esc(tip[:12])}) 30 68 txt',
        '(main) 300 80 txt',
        f'({r["main"][:12]}) 300 68 txt',
        f'(terminal: {esc(state)}) 170 96 txt',
        f'({esc(name)}.main {fwd[1]}  |  main.{esc(name)} {back[1]}) 20 36 txt',
        f'(pair branches on the remote: {esc("yes" if fwd[0] != "-" or back[0] != "-" else "none")}) 20 24 txt',
        'grestore',
        'gsave 1 setlinewidth 0 setgray /Helvetica findfont 8 scalefont setfont',
        *[x for i, n in enumerate(NB[letter]) for x in (
            f'{20 + 150 * i} 20 130 40 box',
            f'newpath 75 130 moveto {85 + 150 * i} 60 lineto stroke',
            f'({esc(NAMES[n])}.eps  U+{ord(n):04X}) {28 + 150 * i} 44 txt',
            f'(neighbour {i + 1} of 2, through its terminal) {28 + 150 * i} 30 txt')],
        'grestore',
        'showpage',
        '%%EOF',
    ]
    return '\n'.join(lines) + '\n', state


def is_eps(path):
    """Why a file is not eps, or '' when it is."""
    if not path.endswith('.eps'):
        return 'name does not end in .eps'
    b = open(path, 'rb').read()
    if not b.startswith(b'%!PS-Adobe-3.0 EPSF-3.0\n'):
        return 'no EPSF header'
    if any(c > 126 or (c < 32 and c != 10) for c in b):
        return 'not plain ASCII'
    t = b.decode('ascii')
    if not re.search(r'^%%BoundingBox: \d+ \d+ \d+ \d+$', t, re.M):
        return 'no BoundingBox'
    if not t.rstrip('\n').endswith('%%EOF'):
        return 'no %%EOF'
    code = ' '.join(l for l in t.splitlines() if not l.startswith('%'))
    code = re.sub(r'\((?:\\.|[^()\\])*\)', ' ', code)                      # strings are not operators
    bad = [w for w in FORBIDDEN if re.search(r'(?<![\w/.-])' + re.escape(w) + r'(?![\w.-])', code)]
    if bad:
        return 'forbidden operator ' + ' '.join(bad)
    if shutil.which('gs'):
        p = subprocess.run(['gs', '-q', '-dNOPAUSE', '-dBATCH', '-dSAFER', '-sDEVICE=bbox', path], capture_output=True, text=True)
        if p.returncode or 'Error' in p.stderr:
            return 'ghostscript: ' + p.stderr.strip().splitlines()[0]
    return ''


def main():
    r = D.refs(sys.argv[1] if len(sys.argv) > 1 else 'origin')
    os.makedirs(OUT, exist_ok=True)
    states = {}
    for l in D.LETTERS:
        text, states[l] = eps(l, r)
        with open(os.path.join(OUT, l + '.eps'), 'w', encoding='ascii', newline='\n') as f:
            f.write(text)
    found = sorted(os.listdir(OUT))
    cells = ['# terminals: one per letter, between the letter and the core (main); every one must be an .eps file',
             '# terminals at ' + time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()) + ' UTC',
             '# rendered by ghostscript: ' + ('yes' if shutil.which('gs') else 'no, gs is not installed; structure checked only')]
    bad = 0
    for l in D.LETTERS:
        why = is_eps(os.path.join(OUT, l + '.eps'))
        bad += bool(why)
        cells.append(f'terminal {l}→main={l}.eps|{"eps" if not why else "not(eps): " + why}|{states[l]}'
                     f'|{l} {r[l][:12] if l in r else "no branch"}|main {r["main"][:12]}')
    links = set()                                                 # read back from the eps files only
    for l in D.LETTERS:
        t = open(os.path.join(OUT, l + '.eps'), encoding='ascii').read()
        for a, b in re.findall(r'^%%\+ link \S+ U\+(\w{4}) -> \S+ U\+(\w{4})$', t, re.M):
            links.add((chr(int(a, 16)), chr(int(b, 16))))
    for a, b in EDGES:
        ok = (a, b) in links and (b, a) in links
        bad += not ok
        cells.append(f'link {a}→{b}={a}.eps → {b}.eps|{"named on both sides" if ok else "not(link): missing on a side"}')
    extra = sorted(x for x in links if x not in EDGES and x[::-1] not in EDGES)
    bad += len(extra)
    per = {l: sum(1 for x in links if x[0] == l) for l in D.LETTERS}
    bad += sum(1 for v in per.values() if v != 2)
    cells.append(f'held links={len(EDGES)} edges, all through eps|every terminal names {sorted(set(per.values()))} neighbours'
                 f'|links outside the DAG: {len(extra)}')
    stray = [n for n in found if not n.endswith('.eps') or n[:-4] not in D.LETTERS]
    bad += len(stray)
    cells.append(f'held terminals={len(D.LETTERS)} letters|{sum(1 for l in D.LETTERS if not is_eps(os.path.join(OUT, l + ".eps")))} eps|faults {bad}'
                 f'|files that are not a letter terminal: {" ".join(stray) or "none"}')
    with open(os.path.join(D.HERE, 'terminals.cells'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(cells) + '\n')
    print('\n'.join(cells))
    return 1 if bad else 0


if __name__ == '__main__':
    raise SystemExit(main())
