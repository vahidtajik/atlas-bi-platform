from pathlib import Path
import json
from xml.etree import ElementTree as ET

root=Path('bi/local')
models=[]
for code in ['EN','FA']:
    base=root/code
    models.append((base/'Atlas.SemanticModel/model.bim').read_bytes())
    visuals=list(base.rglob('visual.json'))
    assert len(visuals)==23
    for v in visuals:
        spec=json.loads(v.read_text(encoding='utf8'))['visual']
        for role in spec['query']['queryState'].values():
            assert all(p['active'] for p in role['projections'])
        if code=='FA':
            title=spec['visualContainerObjects']['title'][0]['properties']['text']['expr']['Literal']['Value']
            assert any('آ'<=c<='ی' for c in title)
assert models[0]==models[1]
for name in ['Atlas','Customers']:
    with open('artifacts/'+name+'.pdf','rb') as pdf:
        assert pdf.read(5)==b'%PDF-'
ET.parse('report/Customers.rdl')
print('Bilingual model parity, 46 visual definitions, Persian titles and output files OK')
