import json,datetime as dt
d=json.load(open('dados/caixa_raw.json'))
d=[r for r in d if not r['mid'].startswith('SALDO DIA')]
seen={};uni=[]
for r in d:
    k=(r['data'],r['hora'],r['doc'],round(r['valor'],2),round(r['saldo'],2))
    if k in seen: continue
    seen[k]=1;uni.append(r)
key=lambda r:(dt.datetime.strptime(r['data'],'%d/%m/%Y'),r['hora'])
pend=sorted(uni,key=key);prev=10269.16;res=[]
while pend:
    day=key(pend[0])[0];cand=[r for r in pend if key(r)[0]==day]
    pick=next((r for r in cand if abs(prev+r['valor']-r['saldo'])<0.005),None)
    if pick is None: print('BREAK',prev,[(r['data'],r['hora'],r['valor'],r['saldo']) for r in cand]);pick=cand[0]
    res.append(pick);pend.remove(pick);prev=pick['saldo']
print(len(d),'->',len(res),'final',round(prev,2))
for m in (9,10,11):
    rs=[r for r in res if int(r['data'][3:5])==m]
    print(m,len(rs),round(sum(r['valor'] for r in rs if r['valor']>0),2),round(sum(r['valor'] for r in rs if r['valor']<0),2),rs[-1]['saldo'])
json.dump(res,open('dados/caixa.json','w'),ensure_ascii=False)
