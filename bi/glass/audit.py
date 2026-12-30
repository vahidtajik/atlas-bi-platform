"""Check the premium build against existing generated projects, not screenshots."""
from content import *
from help_pages import guide,tooltip_id
from overlay import overlay
from itertools import combinations
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def refs(v):
    return {p['queryRef'] for r in v.get('query',{}).get('queryState',{}).values() for p in r['projections']}
def bindings(d):
    return set().union(*(refs(read(p)['visual']) for p in d.glob('*/visuals/*/visual.json')))
def test():
    n=links=filters=total=drills=helps=0
    poses={}
    for lang in ['FA','EN']:
        for kind,name in models.items():
            suffix='-'+kind if kind!='Import' else ''
            d=root/'Release'/('Premium-'+lang+'-'+kind)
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
            visible=order[:len(pages(kind))]
            tips={tooltip_id(i):guide(i) for i in pages(kind)}
            drill=kind!='Insights'
            assert len(order)==len(visible)+int(drill)+len(tips)==len(set(order))
            assert set(order)=={x.name for x in p.iterdir() if x.is_dir()}
            assert set(tips)<=set(order)
            for tip,idx in tips.items():
                meta=read(p/tip/'page.json')
                assert meta['type']==meta['pageBinding']['type']=='Tooltip'
                assert meta['visibility']=='HiddenInViewMode'
                visuals=list((p/tip).glob('visuals/*/visual.json'))
                assert len(visuals)==1 and refs(read(visuals[0])['visual'])=={'Sales.Glass note '+str(idx)+' '+lang}
                box=read(visuals[0])['position']
                for axis,span in [('x','width'),('y','height')]:
                    assert 0<=box[axis]<box[axis]+box[span]<=meta[span]
                helps+=1
            if drill:
                target=order[len(visible)]
                meta=read(p/target/'page.json')
                binding=meta['pageBinding']
                assert meta['type']==binding['type']=='Drillthrough'
                assert meta['visibility']=='HiddenInViewMode'
                arg=binding['parameters'][0]
                f=meta['filterConfig']['filters'][0]
                assert arg['boundFilter']==f['name'] and arg['fieldExpr']==f['field']
                assert f['field']['Column']['Property']=='MonthKey'
                assert f['field']['Column']['Expression']['SourceRef']['Entity']=='Calendar'
                drills+=1
            prior=bindings(src/'Atlas.Report/definition/pages')
            current=bindings(p)
            missing=prior-current
            # Localized presentation measures reference the original numeric measures.
            for k in list(missing):
                if k.replace('Sales.','Sales.Glass FA ') in current:missing.remove(k)
            assert not missing,(lang,kind,missing)
            for key,i in zip(order,pages(kind)+([1] if drill else [])):
                helper=key not in visible
                back=tooltips=0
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
                    containers=v['visualContainerObjects']
                    if 'visualTooltip' in containers:
                        props=containers['visualTooltip'][0]['properties']
                        assert props['section']['expr']['Literal']['Value'].strip("'")==tooltip_id(i)
                        tooltips+=1
                    if typ=='slicer':
                        filters+=1
                        assert len(r)==1 and not slicers.intersection(r)
                        assert v['objects']['data'][0]['properties']['mode']['expr']['Literal']['Value']=="'Dropdown'"
                        if spec(i)[1]==focus:
                            assert v['syncGroup']['groupName']=='Shared '+next(iter(r))
                        slicers.update(r)
                    if typ=='actionButton':
                        props=v['visualContainerObjects']['visualLink'][0]['properties']
                        def value(k):return props[k]['expr']['Literal']['Value'].strip("'")
                        assert value('show')=='true' and value('tooltip').strip()
                        pos=data['position']
                        assert pos['x']==(1214 if lang=='FA' else 18) and pos['width']==208
                        if 'navigationSection' in props:
                            slot,offset=divmod(pos['y']-131,37)
                            assert offset==0 and 0<=slot<len(visible)
                            assert value('type')=='PageNavigation' and value('navigationSection')==visible[slot]
                            assert value('tooltip')==read(p/visible[slot]/'page.json')['displayName']
                            assert pos['height']==34 and visible[slot] not in targets
                            targets.add(props['navigationSection']['expr']['Literal']['Value'].strip("'"))
                            links+=1
                        else:
                            assert pos['y']==649 and pos['height']==42
                            assert value('tooltip')==(('بازگشت' if lang=='FA' else 'Back') if helper else ('پاک کردن فیلترها' if lang=='FA' else 'Reset filters'))
                            if helper:
                                assert value('type')=='Back'
                                back+=1
                            else:
                                assert value('type')=='ClearAllSlicers'
                                reset+=1
                    x,y,w,h=[data['position'][k] for k in ('x','y','width','height')]
                    assert 0<=x<x+w<=1440 and 0<=y<y+h<=810
                    ident=(kind,key,data['name'])
                    if lang=='FA':poses[ident]=(1440-x-w,y,w,h,typ)
                    else:assert poses[ident]==(x,y,w,h,typ)
                    boxes.append((x,y,x+w,y+h,typ))
                for a,b in combinations(boxes,2):
                    if min(a[2],b[2])<=max(a[0],b[0]) or min(a[3],b[3])<=max(a[1],b[1]):continue
                    assert (a[:4]==b[:4] and a[4]==b[4]=='card') or {a[4],b[4]}=={'card','donutChart'},(a,b)
                assert targets==set(visible)-{visible[pages(kind).index(i)]}
                assert (back,reset)==(int(helper),int(not helper))
                assert tooltips==4
                assert slicers==(set() if helper else set(spec(i)[0]))
    print(n-drills,'visible',drills,'drill',helps,'guides',total+helps,'visuals',links,'links',filters,'slicers')
if __name__=='__main__':test()
