#!/usr/bin/env python3
"""SCH-K3 AWS read-only lane: STS identity + S3 ListBucket, not Git auth."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import subprocess

REF = "refs/heads/sch-k3/http-axis"
K3 = {"U": 0, "F": 1, "T": 2}


def b85(n, size):
    return base64.b85encode(n.to_bytes(size, "big")).decode()


def pack(states):
    n = 0
    for s in states:
        n = n * 4 + K3[s]
    return b85(n, (2 * len(states) + 7) // 8)


def AND(*s):
    return "F" if "F" in s else "T" if all(v == "T" for v in s) else "U"


def NOT(s):
    return {"T": "F", "F": "T", "U": "U"}[s]


def status(http):
    if http is None:
        return None
    n = http & 255
    v = ((http > 255) << 15) | n
    return dict(ident=f"{http:03X}", status=f"{v:04X}", bit15=v >> 15,
                u8=f"{n:02X}", not_u8=f"{n ^ 255:02X}",
                inv=f"{(-n) & 255:02X}", xor="FF", and_u8="00",
                nand="FF", base85=b85(v, 2))


def encode(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":")).encode()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def receipt(aws="U", creds="U", identity="U", auth="U", wake="U",
            sts=None, s3=None, error=None, source="NOT_RUN"):
    root = AND(aws, creds, identity, auth, wake)
    active = "T" if root == "T" else "F"
    exit_model = 0 if active == "T" else 1
    after = "".join((aws, creds, identity, auth, "U", wake))
    raw = int.from_bytes(base64.b85decode(pack(after)), "big")
    return dict(source=source, aws=aws, credentials=creds,
                identity=identity, auth_s3_list=auth, mcp="U",
                wake=wake, before=pack("UUUUUU"), after=pack(after),
                delta=b85(raw, 2), sts_http=sts, s3_http=s3,
                register=status(s3 if s3 is not None else sts),
                error=error, root=root, not_root=NOT(root),
                activation=active, idle=NOT(active), exit_model=exit_model,
                exit_base85=b85(exit_model, 1), git_auth="U",
                github_dispatch="F", scope="AWS ListBucket only")


def probe(profile, region, bucket, wake):
    # No implicit live access: caller must supply an authorized profile.
    try:
        import boto3
        from botocore.config import Config
        from botocore.exceptions import ClientError, BotoCoreError
    except ImportError:
        return receipt(wake=wake, error="SDK_UNAVAILABLE")
    s = dict(aws="U", creds="U", identity="U", auth="U", wake=wake,
             source="LIVE_READ_ONLY")
    cfg = Config(connect_timeout=5, read_timeout=10,
                 retries={"mode": "standard", "max_attempts": 2})
    stage = "session"
    try:
        session = boto3.Session(profile_name=profile, region_name=region)
        s["creds"] = "T" if session.get_credentials() else "F"
        if s["creds"] != "T":
            return receipt(**s)
        stage = "sts"
        r = session.client("sts", config=cfg).get_caller_identity()
        s["sts"] = r["ResponseMetadata"]["HTTPStatusCode"]
        s["aws"] = s["identity"] = "T"
        stage = "s3"
        r = session.client("s3", config=cfg).list_objects_v2(
            Bucket=bucket, MaxKeys=1)
        s["s3"] = r["ResponseMetadata"]["HTTPStatusCode"]
        s["auth"] = "T" if 200 <= s["s3"] < 300 else "U"
    except ClientError as e:
        s["aws"] = "T"
        http = e.response.get("ResponseMetadata", {}).get("HTTPStatusCode")
        # Never emit account, bucket, object names or raw provider errors.
        s["error"] = "HTTP_" + str(http) if http else "AWS_CLIENT_ERROR"
        if stage == "s3":
            s["s3"] = http
            s["auth"] = "F" if http in (401, 403) else "U"
        elif stage == "sts":
            s["sts"] = http
            s["identity"] = "F" if http in (401, 403) else "U"
    except BotoCoreError:
        s["error"] = "AWS_SDK_OR_NETWORK_ERROR"
    return receipt(**s)


def selftest():
    t = receipt("T","T","T","T","T",200,200,source="FIXTURE")
    f = receipt("T","T","T","F","T",200,403,source="FIXTURE")
    u = receipt("T","T","T","U","T",200,404,source="FIXTURE")
    assert t["root"] == "T" and t["github_dispatch"] == "F"
    assert f["register"]["status"] == "8093" and f["root"] == "F"
    assert u["register"]["status"] == "8094" and u["root"] == "U"
    x = int(f["register"]["status"],16)^int(u["register"]["status"],16)
    assert x == 7 and (x ^ 65535) == 0xfff8
    assert all(z["github_dispatch"] == "F" for z in (t,f,u))
    return dict(selftest="T", fixtures=3, real_aws="NOT_RUN")


def append(repo, r):
    def git(*a, data=None):
        return subprocess.check_output(["git","-C",repo,*a],input=data)
    def oid(*a,data=None):
        return git(*a,data=data).decode().strip()
    parent=oid("rev-parse",REF)
    log=git("show",parent+":events.jsonl")
    old=[json.loads(l) for l in log.splitlines()]
    if any(e.get("source",{}).get("aws_receipt")==r for e in old):
        return parent
    e=dict(x=len(old)+1,source=dict(type="aws_lane",aws_receipt=r),
           previous_sha256=old[-1]["sha256"],auth="U",
           activation="F",idle="T",dispatch="F")
    e["sha256"]=sha(encode(e))
    blob=oid("hash-object","-w","--stdin",data=log+encode(e)+b"\n")
    # Build tree from existing root entries, avoiding the worktree index.
    lines=git("ls-tree",parent).splitlines()
    lines=[l for l in lines if not l.endswith(b"\tevents.jsonl")]
    lines.append(f"100644 blob {blob}\tevents.jsonl".encode())
    tree=oid("mktree",data=b"\n".join(lines)+b"\n")
    commit=oid("commit-tree",tree,"-p",parent,"-m",
               f"CHNK|X={e['x']}|AWS|ROOT={r['root']}|GIT_AUTH=U")
    git("update-ref",REF,commit,parent)
    return commit


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--selftest",action="store_true")
    p.add_argument("--live",action="store_true")
    p.add_argument("--profile");p.add_argument("--region")
    p.add_argument("--bucket");p.add_argument("--wake",action="store_true")
    p.add_argument("--append-local",metavar="BARE_REPO")
    a=p.parse_args()
    if a.selftest:
        print(json.dumps(selftest()));raise SystemExit(0)
    if a.live and not (a.profile and a.region and a.bucket):
        p.error("--live requires explicit profile, region and bucket")
    r=probe(a.profile,a.region,a.bucket,"T" if a.wake else "F") if a.live \
        else receipt()
    print(json.dumps(r,sort_keys=True))
    if a.append_local:print("LOCAL_COMMIT="+append(a.append_local,r))
    raise SystemExit(r["exit_model"])
