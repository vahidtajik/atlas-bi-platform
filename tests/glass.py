"""Portable page and measure contracts. No SQL instance or local model needed."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path('bi/glass').resolve()))
from content import *
import insight_pages
from overlay import overlay
from help_pages import definitions,tooltip_id
from icons import theme
from itertools import combinations

def luminosity(c):
    values=[int(c[i:i+2],16)/255 for i in [1,3,5]]
    return sum(k*(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x,k in zip(values,[.2126,.7152,.0722]))

for c in [theme['foreground'],theme['secondLevelElements'],*theme['dataColors']]:
    assert (luminosity(c)+.05)/(luminosity('#283550')+.05)>=4.5,c
assert sum(len(pages(k)) for k in models)==23
assert overlay('Import')==overlay('Live')
for kind,model in models.items():
    names=[v['name'] for v in original[model]+overlay(kind)]
    assert len(set(map(str.lower,names)))==len(names)
    for i in pages(kind):
        boxes=panels(i)
        assert len(boxes)==len(views(i))
        for x,y,w,h,_ in boxes:
            assert 34<=x<x+w<=1158 and 304<=y<y+h<=665
        for (x,y,w,h,_),(a,b,c,d,_) in combinations(boxes,2):
            assert x+w<=a or a+c<=x or y+h<=b or b+d<=y
        for lang in ('FA','EN'):
            assert f'Glass note {i} {lang}' in names
        for k in spec(i)[1]:
            assert k in names and 'Glass FA '+k in names
            if timed(i):
                assert all('Glass '+p+' '+k in names for p in ['six','up','down','delta'])
        for typ,cols,key,desc in views(i):
            assert key is None or key in cols
            assert all('.' in c or c in names for c in cols)
        if i>=12:
            previous=[]
            insight_pages.draw(i-12,lambda typ,title,x,y,w,h,r,*rest:previous.append((typ,[v for cols in r.values() for v in cols])))
            for typ,cols in previous:
                if typ=='card':assert cols[0] in spec(i)[1]
                else:assert (typ,cols) in [(t,c) for t,c,_,_ in views(i)]

for kind in models:
    groups={}
    for i in pages(kind):
        keys=spec(i)[1]
        assert groups.setdefault(tooltip_id(i),keys)==keys
        for k in keys:
            assert len(definitions[k])==2 and all(definitions[k])
print('Glass page, analytics, tooltip, measure and palette contracts passed')
