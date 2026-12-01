import re,json,sys,datetime as dt
M={'JAN':1,'FEV':2,'MAR':3,'ABR':4,'MAI':5,'JUN':6,'JUL':7,'AGO':8,'SET':9,'OUT':10,'NOV':11,'DEZ':12}
num=lambda s: float(s.replace('.','').replace(',','.'))
src,ini,out=sys.argv[1],float(sys.argv[2]),sys.argv[3]
L=open(src).read().split('\n')
skip=re.compile(r'(Tem alguma dúvida|metropolitanas\)|TITULAR|^\s*LUZ\s*$|CNPJ XX.XXX|^\s*CONTA_PJ|DE 2026 a \d|^\s*$|^\f|VALORES EM R\$|Ouvidoria|Extrato gerado|Asseguramos|^\s*\d+ de \d+\s*$)')
rows=[];date=None;sign=None;cur=None;saldos={};started=False;unk=[]
for ln in L:
    if 'Movimentações' in ln: started=True;continue
    if not started or skip.search(ln): continue
    m=re.match(r'^(\d{2}) ([A-Z]{3}) (\d{4})\s+(.*)$',ln)
    if m: date=f"{m.group(1)}/{M[m.group(2)]:02d}/{m.group(3)}"; ln=' '*17+m.group(4)
    s=ln.strip()
    if s.startswith('Total de entradas'): sign=1;cur=None;continue
    if s.startswith('Total de saídas'): sign=-1;cur=None;continue
    if s.startswith('Saldo do dia'): saldos[date]=num(s.split()[-1]);cur=None;continue
    m=re.match(r'^ {10,25}(\S.*?)\s{2,}(\S.*?)\s{2,}(\d{1,3}(?:\.\d{3})*,\d{2})\s*$',ln)
    if m: cur=dict(data=date,tipo=m.group(1).strip(),desc=m.group(2).strip(),valor=sign*num(m.group(3)));rows.append(cur);continue
    m=re.match(r'^ {10,25}(\S.*?)\s{2,}(\d{1,3}(?:\.\d{3})*,\d{2})\s*$',ln)
    if m: cur=dict(data=date,tipo=m.group(1).strip(),desc='',valor=sign*num(m.group(2)));rows.append(cur);continue
    if cur and re.match(r'^ {40,}\S',ln): cur['desc']+=' '+s;continue
    unk.append(ln)
print('linhas não lidas:',len(unk)); [print(repr(u)) for u in unk[:15]]
bal=ini;rend={}
for d in sorted(saldos,key=lambda x:dt.datetime.strptime(x,'%d/%m/%Y')):
    bal+=sum(r['valor'] for r in rows if r['data']==d)
    diff=round(saldos[d]-bal,2)
    if abs(diff)>0.005:
        if 0<diff<1: rend[d]=diff
        else: print('QUEBRA',d,round(bal,2),saldos[d])
    bal=saldos[d]
print(len(rows),'ent',round(sum(r['valor'] for r in rows if r['valor']>0),2),'sai',round(sum(r['valor'] for r in rows if r['valor']<0),2),'rend',round(sum(rend.values()),2),'final',round(bal,2))
json.dump(dict(rows=rows,rend=rend,saldos=saldos),open(out,'w'),ensure_ascii=False)
