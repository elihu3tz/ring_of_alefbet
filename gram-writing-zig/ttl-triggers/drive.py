import runpy,sys
g=runpy.run_path(sys.argv[1]); M=g['MATRIX']
for r in M: print(('IDENT=2 ' if r['value']==2 else 'IDENT!=2'), r)
eq=[r for r in M if r['value']==2]; ne=[r for r in M if r['value']!=2]
print('ident=2 match:', [r['match'] for r in eq])
print('ident!=2 match=1:', [r['value'] for r in ne if r['match']==1])
print('ident!=2 match=0:', [r['value'] for r in ne if r['match']==0])
print('ident!=2 trigger=1:', [r['value'] for r in ne if r['trigger']==1])
