import re,glob,json
rx=re.compile(r'^(\d{2}/\d{2}/\d{4}) - (\d{2}:\d{2}:\d{2}) (\d{6}) (.*?) (\d{1,3}(?:\.\d{3})*,\d{2}) ?([CD])\b\s+(\d{1,3}(?:\.\d{3})*,\d{2}) ?([CD])\s*$')
num=lambda s: float(s.replace('.','').replace(',','.'))
out=[];bad=[]
for m in ['setembro','outubro','novembro']:
    for f in sorted(glob.glob(f'dados/ocr/{m}-*.txt')):
        for ln in open(f):
            ln=ln.strip()
            if not re.match(r'^\d{2}/\d{2}/\d{4} -',ln): 
                if 'SALDO ANTERIOR' in ln: print(m,ln)
                continue
            r=rx.match(ln)
            if not r: bad.append((f,ln)); continue
            d,t,doc,mid,v,cd,s,scd=r.groups()
            out.append(dict(mes=m,data=d,hora=t,doc=doc,mid=mid,valor=num(v)*(1 if cd=='C' else -1),saldo=num(s)*(1 if scd=='C' else -1)))
print(len(out),'bad',len(bad))
for b in bad: print(b)
json.dump(out,open('dados/caixa_raw.json','w'),ensure_ascii=False,indent=0)
# bad lines: keep saldo, infer value
rb=re.compile(r'^(\d{2}/\d{2}/\d{4}) - (\d{2}:\d{2}:\d{2}) (\d{6}) ([A-Z ]+?) \S+\s?C?\s+(\d{1,3}(?:\.\d{3})*,\d{2}) ?C$')
for f,ln in bad:
    r=rb.match(ln); d,t,doc,mid,s=r.groups()
    m=f.split('/')[-1].split('-')[0]
    out.append(dict(mes=m,data=d,hora=t,doc=doc,mid=mid.strip(),valor=None,saldo=num(s),ocr_fix=True))
ini={'setembro':10269.16,'outubro':7155.80,'novembro':7489.05}
import datetime as dt
fin={}
for m in ini:
    rows=[r for r in out if r['mes']==m and r['mid']!='SALDO DIA' and not r['mid'].startswith('SALDO DIA')]
    sd=[r for r in out if r['mes']==m and r['mid'].startswith('SALDO DIA')]
    # sort: by date asc, then time asc; ties resolved by saldo chain
    key=lambda r:(dt.datetime.strptime(r['data'],'%d/%m/%Y'),r['hora'])
    rows.sort(key=key)
    # greedy chain: from prev saldo pick among same-day remaining the one whose saldo matches
    prev=ini[m];res=[];pend=rows[:]
    while pend:
        day=key(pend[0])[0]
        cand=[r for r in pend if key(r)[0]==day]
        pick=None
        for r in sorted(cand,key=key):
            if r['valor'] is not None and abs(prev+r['valor']-r['saldo'])<0.005: pick=r;break
        if pick is None:
            for r in sorted(cand,key=key):
                if r['valor'] is None: r['valor']=round(r['saldo']-prev,2); pick=r;break
        if pick is None:
            print('CHAIN BREAK',m,prev,[ (r['data'],r['hora'],r['mid'],r['valor'],r['saldo']) for r in cand][:5]); pick=sorted(cand,key=key)[0]
        res.append(pick);pend.remove(pick);prev=pick['saldo']
    # check SALDO DIA
    for s in sd:
        last=[r for r in res if r['data']==s['data']]
        if last and abs(last[-1]['saldo']-s['saldo'])>0.005: print('SALDO DIA mismatch',s['data'],s['saldo'],last[-1]['saldo'])
    fin[m]=prev
    print(m,len(res),'saldo final',round(prev,2),'entr',round(sum(r['valor'] for r in res if r['valor']>0),2),'saidas',round(sum(r['valor'] for r in res if r['valor']<0),2))
    for i,r in enumerate(res): r['seq']=i
    out=[r for r in out if r['mes']!=m]+res
json.dump(out,open('dados/caixa_raw.json','w'),ensure_ascii=False,indent=0)
