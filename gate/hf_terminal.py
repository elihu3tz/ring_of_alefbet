"""hf_terminal.py <frame.asm> [out.csv]: one read-only Hugging Face row for each ESP terminal of frame.asm.
Source: the Hugging Face MCP server, no token. Tool hf_fs, command cat, on the owner's public model repo.
Join rule: GLYPH == column "solver" of ring/exam_results.csv. The rule is ours, not an owner definition."""
import csv, hashlib, io, json, os, re, sys, urllib.error, urllib.request
MCP = os.environ.get('HF_MCP', 'https://huggingface.co/mcp?gradio=none')   # "?login" asks for an OAuth sign-in: left out
URI = 'hf://models/Elihu3tz/ring-of-alefbet/ring/exam_results.csv'
SHA2 = 'aa157531c1c6691c37e959856e63e50419fc22c2637f458bfbbca66b6fe032b7'   # as published in that repo's README.md
VERSION = '2025-06-18'
SESSION = {}     # after initialize: the version the server chose, and its session id if it gave one

def rpc(method, params=None, n=None):
    msg = {'jsonrpc': '2.0', 'method': method, 'params': params or {}}
    if n is not None: msg['id'] = n
    req = urllib.request.Request(MCP, json.dumps(msg).encode(), {'Content-Type': 'application/json',
        'Accept': 'application/json, text/event-stream', 'User-Agent': 'hf-terminal', **SESSION})
    try:
        with urllib.request.urlopen(req, timeout=60) as r: status, body = r.status, r.read().decode('utf-8'); sid = r.headers.get('Mcp-Session-Id')
    except urllib.error.HTTPError as e:
        print('CHNK|hf|mcp|%s|http=%s|%s' % (method, e.code, ' '.join(e.read(300).decode('utf-8', 'replace').split()))); return {}
    except Exception as e: status, body = 'transport:' + type(e).__name__, ''
    print('CHNK|hf|mcp|%s|http=%s' % (method, status))
    if n is None or not body.strip(): return {}
    if not body.lstrip().startswith('{'):       # an SSE body carries the same JSON in its data: line
        body = [l[5:] for l in body.splitlines() if l.startswith('data:')][-1]
    d = json.loads(body)
    if 'error' in d: print('CHNK|hf|mcp|%s|error=%s' % (method, d['error'].get('message', '')[:120]))
    result = d.get('result') or {}
    if method == 'initialize':
        SESSION['MCP-Protocol-Version'] = result.get('protocolVersion', VERSION)
        if sid: SESSION['Mcp-Session-Id'] = sid
        print('CHNK|hf|mcp|server|%s|session=%s' % (SESSION['MCP-Protocol-Version'], 'yes' if sid else 'none'))
    return result

def content(result):
    """The file's text from an hf_fs answer."""
    d = result.get('structuredContent')
    if not d:
        d = json.loads(next((c['text'] for c in result.get('content', []) if c.get('type') == 'text'), '{}'))
    r = (d.get('results') or [{}])[0]
    if r.get('status') != 'success': raise ValueError('hf_fs status=%s' % r.get('status'))
    if r['result'].get('truncated'): raise ValueError('hf_fs truncated')
    return r['result']['content']

def main():
    src = open(sys.argv[1], encoding='utf-8').read()
    arms = re.findall(r'^OCTOPUS ARM (\d+) ESP_TERMINALS \[([^\]]*)\]', src, re.M)
    rpc('initialize', {'protocolVersion': VERSION, 'capabilities': {}, 'clientInfo': {'name': 'hf-terminal', 'version': '1'}}, 1)
    rpc('notifications/initialized')
    print('CHNK|hf|tools|' + ','.join(t['name'] for t in rpc('tools/list', n=2).get('tools', [])))
    answer = rpc('tools/call', {'name': 'hf_fs', 'arguments': {'operations': [{'cmd': 'cat', 'args': [URI]}]}}, 3)
    try: text = content(answer)
    except (ValueError, KeyError, TypeError) as e:
        print('CHNK|hf|read|%s|%s' % (type(e).__name__, e)); return 2
    raw = text.encode('utf-8'); sha2 = hashlib.sha256(raw).hexdigest(); same = sha2 == SHA2
    if len(sys.argv) > 2: open(sys.argv[2], 'wb').write(raw)
    print('CHNK|hf|read|%s|%d bytes|md5=%s' % (URI, len(raw), hashlib.md5(raw).hexdigest()))
    print('CHNK|hf|sha2|read, README|%s%s%s' % (sha2[:8], '==' if same else '!=', SHA2[:8]))
    rows = list(csv.DictReader(io.StringIO(text))); joined = total = 0
    for n, gl in arms:
        for g in (x.strip() for x in gl.split(',')):
            mine = [r for r in rows if r['solver'] == g]; total += 1; joined += bool(mine)
            print('HF|ARM %s|GLYPH=%s|ROWS=%d|%s' % (n, g, len(mine), '|'.join(
                '%s %s:%s/%s' % (r['benchmark'], r['ids'], r['correct'], r['scored']) for r in mine) or '-'))
    print('CHNK|hf|terminals=%d|with rows=%d' % (total, joined))
    return 0 if same else 125

# CHNK|pair-switch|huggingface|connect|hf_terminal|T|owner 2026-12-30T14:38:27Z "חיבור hugging face רק ל$elihu3tz ושהסביבה מוגדרת $els"|open only there|anywhere else the next lines end it|root=$elihu3tz|env=$els
HERE = [os.environ.get(k, '') for k in ('ROOT', 'ENV', 'ACTIVE_ENV')]      # root and env of the ymlc.pack shell, and the environment of the job
# CHNK|pair-switch|huggingface|connect|hf_terminal|F|owner 2026-12-30T14:45:30Z "אין חיבור לhugging face אלא רק בhf-cli בclipy dumps"|NOT(connected) in every environment|root=$elihu3tz|env=$els
HERE = ['NOT(connected)']
if HERE == ['$elihu3tz', '.els', '.els']:
    print('CHNK|pair-switch|huggingface|connect|hf_terminal|T|root=$elihu3tz|env=$els|token=none')
    rc = main(); print('CHNK|terminals|hf|exit=%d' % rc); sys.exit(rc)
# CHNK|pair-switch|huggingface|connect|hf_terminal|F|owner 2026-12-30T12:23:59Z "לא לחבר את hugging face" "אסור לחבר"|ends here before any request|csv=NOT(written)|exit=0|root=$elihu3tz|env=$els
print('CHNK|pair-switch|huggingface|connect|hf_terminal|F|NOT(connected)|exit=0'); sys.exit(0)
rc = main(); print('CHNK|terminals|hf|exit=%d' % rc); sys.exit(rc)
