import json
from pathlib import Path
from runpy import run_path
import sys

HERE=Path(__file__).resolve().parent
F=run_path(str(HERE/'frontier-adaptive-wall-envelope-attacker-verify.py'))
R=F['R']; cell=R['cell']; wall=F['wall']; envelope=F['envelope']; edge=R['edge']
if sys.flags.optimize:
    raise RuntimeError('Run without Python optimization')

def cell_from_index(index):
    return index % 9 + 1, index // 9 + 1

data=json.loads((HERE/'frontier-footprint-differential.json').read_text(encoding='utf-8-sig'))
assert len(data)>=6
checked=[]
for row in data:
    layout=tuple(wall(x) for x in row['walls'])
    a,b=cell(row['a']),cell(row['b'])
    expected=envelope(layout,a,b,row['turn'],row['horizon'])
    actual={edge(cell_from_index(p),cell_from_index(q)) for p,q in row['edges']}
    assert actual==expected, (row['name'],len(actual),len(expected),sorted(actual^expected)[:10])
    if 'contact straight' in row['name']:
        rank_and_files=('e6','d5','f5') if b==cell('e5') else ('g4','f3','f5')
        straight, *diagonals = map(cell,rank_and_files)
        targets=set(R['movable'](a,b,F['closed'](layout)))
        if 'blocked' in row['name']:
            assert straight not in targets and all(p in targets for p in diagonals)
        else:
            assert straight in targets and all(p not in targets for p in diagonals)
            assert edge(b,straight) in actual
    checked.append({'name':row['name'],'inspectedEdges':len(actual)})
print(json.dumps({'crossImplementationMatches':checked},indent=2))
