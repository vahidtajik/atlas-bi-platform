"""Check the premium build against existing generated projects, not screenshots."""
from content import *
from overlay import overlay
from itertools import combinations
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def refs(v):
    return {p['queryRef'] for r in v.get('query',{}).get('queryState',{}).values() for p in r['projections']}
def bindings(d):
    return set().union(*(refs(read(p)['visual']) for p in d.glob('*/visuals/*/visual.json')))
def test():
    n=links=filters=total=0
    poses={}
    for lang in ['FA','EN']:
        for kind,name in models.items():
            suffix='-'+kind if kind!='Import' else ''
            d=root/('Premium-'+lang+'-'+kind)
            sm=d/'Atlas.SemanticModel'
            src=root/(lang+suffix)
            if kind=='Import':
                db=read(sm/'model.bim')
                before=read(src/'Atlas.SemanticModel/model.bim')
                for t in db['model']['tables']:
                    if t['name']=='Sales':
                        extra=overlay(kind)
                        assert t['measures'][-len(extra):]==extra
                        del t['measures'][-len(extra):]
                assert db==before
            else:
                assert read(sm/'modelReference.json')==read(src/'Atlas.SemanticModel/modelReference.json')
                db=read(root/({'Insights':'insights','Ops':'ops','Live':'deploy'}[kind]+'.json'))['create']['database']
            valid={t['name']+'.'+r['name'] for t in db['model']['tables'] for g in ('columns','measures') for r in t.get(g,[])}
            valid.update('Sales.'+r['name'] for r in overlay(kind))
            p=d/'Atlas.Report/definition/pages'
            order=read(p/'pages.json')['pageOrder']
            assert len(order)==len(pages(kind))
            prior=bindings(src/'Atlas.Report/definition/pages')
            current=bindings(p)
            missing=prior-current
            # Localized presentation measures reference the original numeric measures.
            for k in list(missing):
                if k.replace('Sales.','Sales.Glass FA ') in current:missing.remove(k)
            assert not missing,(lang,kind,missing)
            for key,i in zip(order,pages(kind)):
                n+=1
                targets=set()
                reset=0
                slicers=set()
                boxes=[]
                for path in sorted((p/key).glob('visuals/*/visual.json')):
                    total+=1
                    data=read(path)
                    v=data['visual']
                    r=refs(v)
                    assert r<=valid,(path,r-valid)
                    typ=v['visualType']
                    if typ=='slicer':
                        filters+=1
                        slicers.update(r)
                    if typ=='actionButton':
                        props=v['visualContainerObjects']['visualLink'][0]['properties']
                        if 'navigationSection' in props:
                            targets.add(props['navigationSection']['expr']['Literal']['Value'].strip("'"))
                            links+=1
                        else:
                            assert props['type']['expr']['Literal']['Value']=="'ClearAllSlicers'"
                            reset+=1
                    x,y,w,h=[data['position'][k] for k in ('x','y','width','height')]
                    assert 0<=x<x+w<=1440 and 0<=y<y+h<=810
                    ident=(kind,i,data['name'])
                    if lang=='FA':poses[ident]=(1440-x-w,y,w,h,typ)
                    else:assert poses[ident]==(x,y,w,h,typ)
                    boxes.append((x,y,x+w,y+h,typ))
                for a,b in combinations(boxes,2):
                    if min(a[2],b[2])<=max(a[0],b[0]) or min(a[3],b[3])<=max(a[1],b[1]):continue
                    assert (a[:4]==b[:4] and a[4]==b[4]=='card') or {a[4],b[4]}=={'card','donutChart'},(a,b)
                assert targets==set(order)-{key} and reset==1
                assert slicers==set(spec(i)[0])
    print(n,'pages',total,'visuals',links,'links',filters,'slicers')
if __name__=='__main__':test()
