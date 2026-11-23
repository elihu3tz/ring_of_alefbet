"""stats/make_clipy.py -- packs the NOTEXEC set into one self-contained envelope: notexec.clipy

.clipy (as defined here) = a CLI Python script that carries its members inside itself:
a manifest (name, kind, bytes, sha256) plus each member as base64, text and binary alike.
Stdlib only; the envelope needs no Qiskit to list, verify, extract or run.

Build:  python stats/make_clipy.py
Use:    python stats/notexec.clipy list | verify | extract [dir] | run | cat <name>
"""
import base64, hashlib, json, os, sys, textwrap

HERE = os.path.dirname(os.path.abspath(__file__))
MEMBERS = [                                  # (file, kind)
    ('notexec_nasm.asm',      'nasm x86-64 win64 source, HEX -> gematria analyzer'),
    ('notexec_normal_qpy.py', 'python source, builds the normal QPY (needs qiskit numpy)'),
    ('notexec_normal.qpy',    'qiskit QPY binary, normal distribution, 3 qubits'),
    ('notexec_lognormal.py',  'python source, log-normal distribution'),
    ('notexec_lognormal.pyc', 'cpython %d.%d bytecode of notexec_lognormal.py' % sys.version_info[:2]),
]

RUNTIME = r'''
import base64, hashlib, importlib.util, marshal, os, sys

def data(name):
    return base64.b64decode(''.join(PAYLOAD[name].split()))

def entry(name):
    for m in MANIFEST['members']:
        if m['name'] == name:
            return m
    raise SystemExit('no member ' + name)

def cmd_list():
    print('%s  hex=%s  members=%d' % (MANIFEST['envelope'], MANIFEST['hex'], len(MANIFEST['members'])))
    for m in MANIFEST['members']:
        print('  %-24s %6d B  %s  %s' % (m['name'], m['bytes'], m['sha256'][:12], m['kind']))

def cmd_verify():
    bad = 0
    for m in MANIFEST['members']:
        d = data(m['name'])
        ok = len(d) == m['bytes'] and hashlib.sha256(d).hexdigest() == m['sha256']
        bad += not ok
        print('  %-24s %s' % (m['name'], 'OK' if ok else 'FAIL'))
    print('ALL %d MEMBERS VERIFIED' % len(MANIFEST['members']) if not bad else 'VERIFICATION FAILED')
    return 1 if bad else 0

def cmd_extract(dest='.'):
    os.makedirs(dest, exist_ok=True)
    for m in MANIFEST['members']:
        path = os.path.join(dest, m['name'])
        with open(path, 'wb') as f:
            f.write(data(m['name']))
        print('  wrote', path)

def cmd_cat(name):
    entry(name)
    sys.stdout.buffer.write(data(name))

def cmd_run():
    """Run the log-normal member: the .pyc when its magic matches this Python, else its source."""
    pyc = data('notexec_lognormal.pyc')
    if pyc[:4] == importlib.util.MAGIC_NUMBER:
        code = marshal.loads(pyc[16:])
    else:
        print('# pyc magic differs from this Python, compiling the carried source', file=sys.stderr)
        code = compile(data('notexec_lognormal.py'), 'notexec_lognormal.py', 'exec')
    exec(code, {'__name__': '__main__'})

def main(argv):
    cmds = {'list': cmd_list, 'verify': cmd_verify, 'extract': cmd_extract, 'cat': cmd_cat, 'run': cmd_run}
    if len(argv) < 2 or argv[1] not in cmds:
        print('usage: python notexec.clipy list | verify | extract [dir] | run | cat <name>')
        return 2
    return cmds[argv[1]](*argv[2:]) or 0

if __name__ == '__main__':
    raise SystemExit(main(sys.argv))
'''


def main():
    manifest = {'envelope': 'notexec.clipy', 'format': 'clipy 1', 'hex': '4E 4F 54 45 58 45 43 01', 'members': []}
    payload = {}
    for name, kind in MEMBERS:
        d = open(os.path.join(HERE, name), 'rb').read()
        manifest['members'].append({'name': name, 'kind': kind, 'bytes': len(d),
                                    'sha256': hashlib.sha256(d).hexdigest()})
        payload[name] = '\n' + '\n'.join(textwrap.wrap(base64.b64encode(d).decode(), 100)) + '\n'
    out = ['#!/usr/bin/env python3',
           '# notexec.clipy -- CLI Python envelope, written by stats/make_clipy.py; do not edit by hand.',
           '# python notexec.clipy list | verify | extract [dir] | run | cat <name>',
           'MANIFEST = ' + json.dumps(manifest, indent=1, ensure_ascii=False),
           'PAYLOAD = {']
    for name, b64 in payload.items():
        out.append('%r: """%s""",' % (name, b64))
    out.append('}')
    out.append(RUNTIME)
    path = os.path.join(HERE, 'notexec.clipy')
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(out))
    print('written', path, os.path.getsize(path), 'B')


if __name__ == '__main__':
    main()
