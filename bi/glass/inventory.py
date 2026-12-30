"""Audit generated PBIP projects and the field bindings behind each page."""
from pathlib import Path
import json

root = Path('bi/local')
def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

for lang in ('FA','EN'):
    total=0
    for suffix in ('','-Live','-Ops','-Insights'):
        name=lang+suffix
        base=root/name
        project=read(base/f'Atlas-{name}.pbip')
        report=base/project['artifacts'][0]['report']['path']
        semantic=report/read(report/'definition.pbir')['datasetReference']['byPath']['path']
        pages=report/'definition/pages'
        ids=read(pages/'pages.json')['pageOrder']
        db=read(root/({'-Ops':'ops','-Insights':'insights'}.get(suffix,'deploy')+'.json'))['create']['database']
        if suffix:
            assert 'Initial Catalog='+db['name']+';' in read(semantic/'modelReference.json')['connectionString']
        else:
            db=read(semantic/'model.bim')
        fields={(t['name'],x['name']) for t in db['model']['tables'] for group in ('columns','measures') for x in t.get(group,[])}
        print(name,len(ids),db.get('name','Import'),sum(len(t.get('measures',[])) for t in db['model']['tables']))
        for key in ids:
            page=pages/key
            visuals=list(page.glob('visuals/*/visual.json'))
            print(' ',read(page/'page.json')['displayName'],len(visuals))
            for path in visuals:
                for role in read(path)['visual']['query']['queryState'].values():
                    for proj in role['projections']:
                        ref=next(iter(proj['field'].values()))
                        assert (ref['Expression']['SourceRef']['Entity'],ref['Property']) in fields,path
        total+=len(ids)
    assert total==17
