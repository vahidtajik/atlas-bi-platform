import csv
from decimal import Decimal as D
def rows(file):
    with open(file,encoding='utf-8-sig') as f:
        return list(csv.reader(f))[1:]
sql=rows('artifacts/months.csv')
dax=rows('data/raw/dax.csv')
assert len(sql)==len(dax)==41
for i,((m,n,s,p,k,r),(date,sales,profit,margin,count,mean,growth,change,target,gap)) in enumerate(zip(sql,dax)):
    assert m==date and D(s)==D(sales) and D(p)==D(profit) and D(k)==D(count)
    assert abs(D(margin)-D(p)/D(s))<D('1e-10') and abs(D(mean)-D(r)/D(k))<=D('0.0001')
    if i:
        assert abs(D(growth)-(D(s)/D(sql[i-1][2])-1))<D('1e-10')
        assert D(change)==D(p)-D(sql[i-1][3])
    else:
        assert not growth and not change
    if i>=39:
        assert D(target)==D('0.25') and abs(D(gap)-100*(D(margin)-D(target)))<D('1e-8')
    else:
        assert not target and not gap
client,profit,sales,loss,restricted=rows('data/raw/scope.csv')[0]
assert D(profit)==sum(D(x[3]) for x in sql) and D(sales)==sum(D(x[2]) for x in sql)
assert D(client)==2200 and D(loss)==-13520 and not restricted
print('41 SQL / DAX periods matched, including invoice means, growth, target scope and profit changes')
