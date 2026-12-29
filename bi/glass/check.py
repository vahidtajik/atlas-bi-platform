"""Structural preview checks. Run after generating both PBIP projects."""
from pathlib import Path
import json

root=Path('bi/local')
def read(path):
    return json.loads(path.read_text(encoding='utf8'))

model=read(root/'glass.json')['create']['database']
fields={t['name']+'.'+v['name'] for t in model['model']['tables']
        for collection in ('columns','measures') for v in t.get(collection,[])}
positions={}
for lang in ('FA','EN'):
    project=root/('Glass-'+lang)
    ref=read(project/'Atlas.SemanticModel/modelReference.json')
    assert ref['connectionType']=='analysisServicesDatabaseLive'
    assert 'Initial Catalog='+model['name']+';' in ref['connectionString']
    report=project/'Atlas.Report'
    pages=report/'definition/pages'
    ids=read(pages/'pages.json')['pageOrder']
    assert len(set(ids))==3
    for page_id in ids:
        page=pages/page_id
        definition=read(page/'page.json')
        assert definition['width']==1440 and definition['height']==810
        background=definition['objects']['background'][0]['properties']['image']['image']
        png=background['url']['expr']['ResourcePackageItem']['ItemName']
        assert (report/'StaticResources/RegisteredResources'/png).is_file()
        targets=set()
        types=[]
        for path in page.glob('visuals/*/visual.json'):
            item=read(path)
            pos=item['position']
            x,y,w,h=[pos[k] for k in ('x','y','width','height')]
            assert 0<=x<x+w<=1440 and 0<=y<y+h<=810
            key=(page_id,item['name'])
            if lang=='FA':
                positions[key]=(1440-x-w,y,w,h)
            else:
                assert positions[key]==(x,y,w,h)
            visual=item['visual']
            types.append(visual['visualType'])
            for role in visual.get('query',{}).get('queryState',{}).values():
                for p in role['projections']:
                    assert p['queryRef'] in fields,p
            if visual['visualType']=='actionButton':
                props=visual['visualContainerObjects']['visualLink'][0]['properties']
                if 'navigationSection' in props:
                    targets.add(props['navigationSection']['expr']['Literal']['Value'].strip("'"))
                else:
                    assert props['type']['expr']['Literal']['Value']=="'ClearAllSlicers'"
        assert targets==set(ids)-{page_id}
        assert types.count('slicer')==1 and types.count('actionButton')==3
        assert types.count('lineChart')>=4 and types.count('card')>=15
        print(lang,page_id,len(types),'visuals, references and bounds OK')
