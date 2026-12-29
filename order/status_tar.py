# status_tar.py NOTE OUT -- the condition is $status and 255-$status (owner 02:42Z); the error over 255 moves between 254 and 256, in the tar of exit-read/error_tar.py.
# closed: $status=0 and other=255 | goes on: $status=0 and other 254 or 256, error -1 or +1 kept (owner 00:28Z, plumbing/points.py) | stops: anything else, 125
# header returned=<$status>,<other>  exit=<0 closed or goes on, 125 stops>; Luhn digit, gitblob; 24 cycles, the tar that comes out goes in again.
import sys,pathlib; here=pathlib.Path(__file__).resolve().parent; sys.path[:0]=[str(here),str(here.parent/"exit-read")]
import ways as W,error_tar as T
note=pathlib.Path(sys.argv[1]).read_bytes(); out=pathlib.Path(sys.argv[2]); out.mkdir(parents=True,exist_ok=True); RUN="1"; bad=0
def word(a,b): e=a+b-255; return "stops" if a or abs(e)>1 else "goes on" if e else "closed"
want={("ok",254):"goes on",("ok",255):"closed",("ok",256):"goes on"}
for case in("ok","note","gone"):
    for n in(254,255,256):
        d,o,w=W.make(note)
        if case!="ok": W.change(d,o,note,case=="gone")
        a=W.status(W.A,d,w); b=n-W.status(W.B,d,w); v=word(a,b); x="125" if v=="stops" else "0"
        body=f"CHNK|status|{case}|base={n}|status={a}|other={b}|sum={a+b}|error={a+b-255}|{v}|exit={x}\n".encode()
        m=[("status.chnk",f"{a},{b}",x,body)]; t=T.build(RUN,m); g=T.blob(t); (out/(g+".tar")).write_bytes(t); first=g; held=0
        try:
            for k in range(1,25): t,g,m=T.cycle(RUN,t,g,m,k); held=k
        except T.Broken as e: print("CHNK|cycle|",held+1,e)
        back=T.opened(RUN,t,g)[0]; same=held==24 and back[1:]==(f"{a},{b}",x,body); bad|=not same or v!=want.get((case,n),"stops")
        print(body.decode().strip()+f"|cycles={held}/24|{'==' if same else '!='}|gitblob={first}")
sys.exit(125 if bad else 0)
