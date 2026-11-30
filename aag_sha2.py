import hashlib, json
T,F,U=(1,1),(1,0),(0,0)
def negate(s):
    if s not in (T,F,U): raise ValueError('invalid state')
    k,v=s
    return k,k & (1^v)
def chain(p,a,b):
    if tuple(map(len,(p,a,b)))!=(64,40,40): raise ValueError('invalid digest length')
    return hashlib.sha256(bytes.fromhex(p+a+b)).hexdigest()
def main():
    ma='16bac1e745cb344e4c85ccdf0048ffb66dfcc142'
    st='819c3dfe25be0e297f6801429cd807776c851f77'
    r3='00f2fbb4d50c137d3560eed533e2128b3a0078c7'
    assert [negate(x) for x in (T,F,U)]==[F,T,U]
    assert all(negate(negate(x))==x for x in (T,F,U))
    p='0'*64; rows=[]
    for a,b,s in ((ma,st,T),(st,r3,U),(r3,ma,U)):
        p=chain(p,a,b)
        rows.append(dict(source_sha1=a,target_sha1=b,chain_sha256=p,aag=s,not_aag=negate(s)))
    return dict(schema='ma/aag-sha2/1',scope='logical reference chain; R3 content unverified',verified_mask=3,unknown_mask=4,edges=rows,assertion='PASS')
if __name__=='__main__': print(json.dumps(main(),indent=2))
