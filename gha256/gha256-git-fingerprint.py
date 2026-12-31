#!/usr/bin/env python3
"""Bind a user-declared GHA256 state sequence to an exact structural mapping file.
This does NOT derive U/T/F from the mapping or implement the undisclosed GHA256 algorithm.
"""
import argparse, datetime, hashlib, json, pathlib, re, subprocess, sys
from zoneinfo import ZoneInfo

def canonical(x):
    return json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mapping',type=pathlib.Path)
    p.add_argument('--sequence',help='GHA256 states supplied by the original evaluator (U/T/F)')
    p.add_argument('--output',type=pathlib.Path,default=pathlib.Path('gha256-fingerprint.json'))
    p.add_argument('--gpg-fingerprint',help='Full OpenPGP fingerprint; signs the report if provided')
    p.add_argument('--repo',type=pathlib.Path,help='Existing Git repository to record HEAD and tree IDs (no modifications)')
    a=p.parse_args()
    if a.sequence is not None and not re.fullmatch(r'[UTF]+',a.sequence): p.error('Sequence must be nonempty and contain only U, T, F')
    data=a.mapping.read_bytes()
    if not data: p.error('Empty mapping is not supported')
    classification=('INVALID' if 'F' in a.sequence else 'VERY_STRONG' if a.sequence=='TTTTTTTT' else 'STRONG' if a.sequence=='TTTTTUUU' else 'VALID') if a.sequence is not None else 'UNASSESSED'
    structural={'profile':'ELIHU-GHA256-BINDING/1','mapping_sha256':hashlib.sha256(data).hexdigest(), 'sequence':a.sequence,'classification':classification}
    digest=hashlib.sha256(b'ELIHU-GHA256-BINDING/1\0'+canonical(structural)).hexdigest()
    now=datetime.datetime.now(datetime.timezone.utc)
    report={'identity_label':'$elihu3tz','structural':structural,'fingerprint_sha256':digest,'time_utc':now.isoformat(),'time_israel':now.astimezone(ZoneInfo('Asia/Jerusalem')).isoformat(),'status':'DECLARED_SEQUENCE_NOT_INDEPENDENTLY_DERIVED' if a.sequence is not None else 'SEQUENCE_NOT_PROVIDED','mapping_file':a.mapping.name}
    if a.repo:
        def git(*args):
            return subprocess.check_output(['git','-C',str(a.repo),*args],text=True,stderr=subprocess.DEVNULL).strip()
        try: report['git']={'commit':git('rev-parse','HEAD'),'tree':git('rev-parse','HEAD^{tree}'),'object_format':git('rev-parse','--show-object-format')}
        except subprocess.CalledProcessError: p.error('Invalid Git repo or no commit yet')
    if a.output.exists() or pathlib.Path(str(a.output)+'.asc').exists(): p.error('Output or signature already exists; refusing overwrite')
    a.output.write_bytes(json.dumps(report,indent=2,ensure_ascii=False,sort_keys=True).encode()+b'\n')
    if a.gpg_fingerprint:
        try: subprocess.run(['gpg','--batch','--local-user',a.gpg_fingerprint,'--armor','--detach-sign','--output',str(a.output)+'.asc',str(a.output)],check=True)
        except subprocess.CalledProcessError:
            a.output.unlink(missing_ok=True)
            raise
    print('Status:',classification)
    print('Structural binding fingerprint (SHA-256):',digest)
    print('Mapping SHA-256:',structural['mapping_sha256'])
    print('Report:',a.output)
    if a.gpg_fingerprint: print('GPG signature:',str(a.output)+'.asc')
    if classification=='INVALID': sys.exit(2)

if __name__=='__main__': main()
