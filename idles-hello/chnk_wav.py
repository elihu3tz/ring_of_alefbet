# CHNK as sound. usage: python chnk_wav.py say "TEXT" out.wav|out.w64   /   python chnk_wav.py hear file
import sys,struct,hashlib
R=8000;B=3710;H=400            # 3710 samples = one beat at 129.38 bpm; click = first 400 samples
G=lambda n:n+bytes.fromhex('f3acd3118cd100c04f8edb8a')
RIFF=b'riff'+bytes.fromhex('2e91cf11a5d628db04c10000')
def bits(t): return ''.join(f'{x:08b}' for x in t.encode('cp1255'))
def pcm(b):
    o=bytearray()
    for i,x in enumerate(b):
        p=5 if i%8==0 else 8   # first beat of a byte is higher
        o+=b''.join(struct.pack('<h',(9000 if k//p%2 else -9000) if x=='1' and k<H else 0) for k in range(B))
    return bytes(o)
def wav(d): return b'RIFF'+struct.pack('<I',36+len(d))+b'WAVEfmt '+struct.pack('<IHHIIHH',16,1,1,R,2*R,2,16)+b'data'+struct.pack('<I',len(d))+d
def w64(d):
    f=struct.pack('<HHIIHH',1,1,R,2*R,2,16); pad=b'\0'*(-len(d)%8)
    body=G(b'wave')+G(b'fmt ')+struct.pack('<Q',40)+f+G(b'data')+struct.pack('<Q',24+len(d))+d+pad
    return RIFF+struct.pack('<Q',24+len(body))+body
def hear(f):
    if f[:4]==b'RIFF': n=struct.unpack('<I',f[40:44])[0]; d=f[44:44+n]
    else: n=struct.unpack('<Q',f[96:104])[0]-24; d=f[104:104+n]
    s=struct.unpack(f'<{len(d)//2}h',d)
    b=''.join('1' if max(map(abs,s[i:i+H]))>3000 else '0' for i in range(0,len(s),B))
    return bytes(int(b[i:i+8],2) for i in range(0,len(b),8)).decode('cp1255')
if sys.argv[1]=='say':
    d=pcm(bits(sys.argv[2])); f=(w64 if sys.argv[3].endswith('.w64') else wav)(d); open(sys.argv[3],'wb').write(f)
    print('beats',len(d)//2//B,'sha256',hashlib.sha256(f).hexdigest())
else: print(hear(open(sys.argv[2],'rb').read()))
