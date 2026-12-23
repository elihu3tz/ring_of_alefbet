# reads mos.binc literally and by transcoding its embedded payload, in base85 (ascii85) and base15 (3 digits per byte)
import base64, gzip, hashlib, io, re, sys, tarfile
A = '0123456789abcde'
e15 = lambda d: ''.join(A[v // 225] + A[v // 15 % 15] + A[v % 15] for v in d)
def d15(s):
    if len(s) % 3 or set(s) - set(A):
        raise ValueError('not base15')
    return bytes(A.index(s[i]) * 225 + A.index(s[i + 1]) * 15 + A.index(s[i + 2]) for i in range(0, len(s), 3))
e85 = lambda d: base64.a85encode(d).decode()
b = ''
on = False
for l in open(sys.argv[1], encoding='ascii').read().splitlines():
    if '!!binary' in l:
        on = True
    elif on and re.fullmatch(r'\s*[A-Za-z0-9+/=]+\s*', l):
        b += l.strip()
    elif on:
        break
for n, f in (('b85', base64.a85decode), ('b15', d15)):
    try:
        f(b); r = 'T'
    except ValueError as e:
        r = 'F|' + type(e).__name__
    print(f'read|{n}|literal|{r}')
raw = base64.b64decode(b)
print(f'payload|gzip|{len(raw)} bytes|sha256={hashlib.sha256(raw).hexdigest()}')
a, c = e85(raw), e15(raw)
print(f'to b85|{len(a)} chars|roundtrip={"T" if base64.a85decode(a) == raw else "F"}')
print(f'to b15|{len(c)} chars|roundtrip={"T" if d15(c) == raw else "F"}')
t = tarfile.open(fileobj=io.BytesIO(raw), mode='r:gz')
M = {m.name: t.extractfile(m).read() for m in t if m.isfile()}
for k, l in enumerate(M['github_state.log'].splitlines(), 1):
    if b'chunkic' in l:
        print(f'github_state.log:{k}|b85|{e85(l)}')
        print(f'github_state.log:{k}|b15|{e15(l)}')
for v in sorted({int(x) for x in re.findall(rb'(?:git|script)_exit=(\d+)', M['LC.bin'])}):
    print(f'LC.bin|exit={v}|b15={e15(bytes([v]))}|b85={e85(bytes([v]))}')
