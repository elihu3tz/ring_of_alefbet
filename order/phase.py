# phase.py NOTE -- A and B fire together, at phase difference pi (owner 02:40Z: "בכל מחזור pi הם הפוכי סימן/ביט/מינימום/מקסימום").
# one side gives $status, the other 255-$status, and they change sides every pi. closed: $status of A is 0 and the sum is 255.
import sys,pathlib,multiprocessing as M; sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent)); import ways as W
def go(f,d,want,bar,q,n): bar.wait(20); q.put((n,W.status(f,d,want)))
def exp(case,n):
    d,o,want=W.make(n); seen=[]
    for t in range(4):
        if (case in("note","gone") and t==0) or (case=="mid" and t==2): W.change(d,o,n,case=="gone")
        q=M.Queue(); b=M.Barrier(2); ps=[M.Process(target=go,args=(f,d,want,b,q,x)) for f,x in((W.A,"A"),(W.B,"B"))]
        [p.start() for p in ps]; r=dict((q.get(timeout=20),q.get(timeout=20))); [p.join() for p in ps]
        c=t%2; a=255-r["A"] if c else r["A"]; o2=r["B"] if c else 255-r["B"]; ok=r["A"]==0 and a+o2==255; seen.append(ok)
        print(f"CHNK|phase|{case}|{t}pi|sign={'-+' if c else '+-'}|bit={c}{1-c}|status={r['A']}|A={a}|B={o2}|sum={a+o2}|{'==' if ok else '!='}")
    return seen
if __name__=="__main__":
    n=pathlib.Path(sys.argv[1]).read_bytes(); want=dict(ok=[1,1,1,1],note=[0]*4,mid=[1,1,0,0],gone=[0]*4); bad=0
    for c in want: bad|=[int(x) for x in exp(c,n)]!=want[c]
    sys.exit(125 if bad else 0)
