import os,re,sys,tempfile
IDENT=2; IGN="/.sch-state/cwd-reset.log"
def classify(l): return IDENT if re.fullmatch(r"Shell cwd was reset to [^\r\n]+",l) else None
def trigger(l,root,mode="NOT_GITHISTORY"):
    i=classify(l)
    if i is None: return ("JL",)
    print(f"CHNK|node|{i}|classify|cwd|T|{l}")
    if mode!="NOT_GITHISTORY": return ("LEDGER",)
    sd=os.path.join(root,".sch-state"); os.makedirs(sd,exist_ok=True)
    open(os.path.join(sd,"cwd-reset.log"),"a").write(f"IDENT={i}|{l}\n")
    g=os.path.join(root,".gitignore"); e=open(g).read().splitlines() if os.path.isfile(g) else []
    if IGN not in e: open(g,"a").write(f"\n# SCH-K3 / IDENT={i}\n{IGN}\n")
    print(f"CHNK|node|{i}|trigger|cwd|T|GITIGNORE"); return ("GITIGNORE",)
r=tempfile.mkdtemp(); L="Shell cwd was reset to /home/user"
print(trigger("main.bundle: roots { 90a9bc2 }",r))
print(trigger(L,r)); print(trigger(L,r)); print(trigger(L,r,mode="GITHISTORY"))
print("--- .gitignore"); print(open(r+"/.gitignore").read(),end="")
print("--- cwd-reset.log"); print(open(r+"/.sch-state/cwd-reset.log").read(),end="")
