#!/usr/bin/env python3
"""Read-only implementation of the HANDLER in frame.asm (owner's spec), plus gate444.x logic.
Reads STATION lines and RADIX27 from frame.asm itself. GET only; no writes, no tel, no wake."""
import json, os, re, sys, urllib.parse, urllib.request, urllib.error
src = open(sys.argv[1], encoding='utf-8').read()
REPO = re.search(r'^REPOSITORY := "([^"]+)"', src, re.M).group(1)
REST = "https://api.github.com/repos/" + REPO
RADIX27 = re.search(r'^RADIX27 := "([^"]+)"', src, re.M).group(1)
ST = re.findall(r'^STATION (\S+), ([0-9A-F]{2}), (AGENT|BRANCH),\s+([TFU]), "([0-9a-f]*)"', src, re.M)
tok = os.environ.get('GITHUB_TOKEN', '')
pct = lambda g: urllib.parse.quote(g, safe='')
def get(url):
    req = urllib.request.Request(url, headers={'Accept': 'application/vnd.github+json', 'User-Agent': 'frame-handler'})
    if tok: req.add_header('Authorization', 'Bearer ' + tok)
    try:
        with urllib.request.urlopen(req, timeout=20) as r: return r.status, json.load(r)
    except urllib.error.HTTPError as e: return e.code, None
    except Exception as e: return 'transport:' + type(e).__name__, None
nT = 0
for g, inode_decl, route, snap_state, snap in ST:
    inode = '%02X' % (0xE0 + RADIX27.index(g))
    if route == 'AGENT':
        ref = 'refs/agents/' + g + '/head'; url = REST + '/git/ref/agents/' + pct(g) + '/head'
    else:
        ref = 'refs/heads/' + g; url = REST + '/git/ref/heads/' + pct(g)
    status, body = get(url)
    if status == 200 and isinstance(body, dict) and body.get('ref') == ref and body.get('object', {}).get('type') == 'commit' and body['object'].get('sha'):
        state, commit, reason = 'T', body['object']['sha'], ''
    else:
        state, commit = 'U', ''
        reason = str(status) if not (status == 200 and isinstance(body, list)) else '200:prefix-list-not-exact'
    nT += state == 'T'
    match = ('T' if commit.startswith(snap) else 'F') if commit else 'U'
    print('[MSG]'); print('GLYPH=' + g); print('INODE=' + inode); print('REF=' + ref)
    print('REF_STATE=' + state); print('COMMIT=' + commit); print('TEL=tel:///' + pct(g)); print('ACK=U')
    print('[END]')
    print('CHNK|station|%s|%s|inode_decl=%s|%s|%s|REF_STATE=%s|COMMIT=%s|snapshot=%s(len %d)|SNAPSHOT_MATCH=%s%s' % (
        g, inode, inode_decl, 'INODE_MATCH=' + ('T' if inode == inode_decl else 'F'), route, state, commit or '-', snap, len(snap), match,
        ('|reason=' + reason) if reason else ''))
print('CHNK|stations|%d|REF_STATE_T=%d|REF_STATE_U=%d' % (len(ST), nT, len(ST) - nT))
# gate444.x: LOADER_RESULT is the observed receipt. No ELF loader runs in this step.
LOADER_RESULT = os.environ.get('LOADER_RESULT', 'UNRESOLVED')
HV = 'F' if LOADER_RESULT == 'invalid ELF header' else ('T' if LOADER_RESULT == 'loaded' else 'U')
def NAND(*x): return 'T' if 'F' in x else ('U' if 'U' in x else 'F')
G = NAND(HV, HV)
print('CHNK|gate444|LOADER_RESULT=%s|HEADER_VALID=%s|G444=%s' % (LOADER_RESULT, HV, G))
if G == 'T': print('ERROR=444 STATUS=LOAD_FAILED DETAIL="invalid ELF header"')
elif G == 'F': print('STATUS=LOADED')
else: print('G444=U LOADER_RESULT=UNRESOLVED')
