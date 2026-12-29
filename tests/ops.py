"""Build both live editions in isolation. Check layout, translations and model bindings."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, 'bi')
from ops_model import model
from insight_model import model as insight_model

def read(path):
    return json.loads(path.read_text(encoding='utf8'))

def check(root, fa, extra=False):
    source=insight_model if extra else model

    fields = {(t['name'], c['name'], kind)
              for t in source['tables'] for kind, group in [('Column','columns'), ('Measure','measures')]
              for c in t.get(group, [])}

    subprocess.run([sys.executable,'bi/report.py','--insights' if extra else '--ops','--out',root]+(['--fa'] if fa else []),check=True)
    base = Path(root)/(('FA' if fa else 'EN')+('-Insights' if extra else '-Ops'))
    assert ('Initial Catalog=AtlasInsights;' if extra else 'Initial Catalog=AtlasOps;') in read(base/'Atlas.SemanticModel/modelReference.json')['connectionString']
    pages = base/'Atlas.Report/definition/pages'
    order = read(pages/'pages.json')['pageOrder']
    assert len(set(order)) == len(order) == (3 if extra else 10)
    bindings = []
    for key in order:
        page = read(pages/key/'page.json')
        rects = []
        for path in sorted((pages/key).glob('visuals/*/visual.json')):
            obj = read(path)
            pos = obj['position']
            x,y = pos['x'],pos['y']
            r,b = x+pos['width'], y+pos['height']
            assert 0 <= x < r <= page['width'] and 0 <= y < b <= page['height']
            assert all(x>=R or r<=X or y>=B or b<=Y for X,Y,R,B in rects)
            rects.append((x,y,r,b))
            for role in obj['visual']['query']['queryState'].values():
                for p in role['projections']:
                    kind, ref = next(iter(p['field'].items()))
                    binding = (ref['Expression']['SourceRef']['Entity'],ref['Property'],kind)
                    assert binding in fields, binding
                    if fa:
                        assert any('آ' <= c <= 'ی' for c in p['displayName']), p
                    bindings.append(binding)
        assert len(rects) >= (4 if extra else 9)
    return bindings

with tempfile.TemporaryDirectory() as tmp:
    assert check(tmp,False) == check(tmp,True)
    print('Both editions passed,',len(list((Path(tmp)/'EN-Ops').rglob('visual.json'))),'visuals each')
    assert check(tmp,False,True) == check(tmp,True,True)
    print('Insights bilingual bindings passed')
