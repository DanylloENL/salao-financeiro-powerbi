import re,json,subprocess,csv,glob
D='dados/originais/'
num=lambda s: float(s.replace('.','').replace(',','.').replace(' ',''))
items=[]
# Caixa Elo: vencimento -> data do pagamento no extrato
pag={'setembro':('2026-09-15',269.79),'outubro':('2026-10-14',380.08),'novembro':('2026-11-16',365.36)}
for f in glob.glob(D+'comprovante*fatura_caixa_*.pdf'):
    m=re.search(r'fatura_caixa_(\w+)\.pdf',f).group(1)
    t=subprocess.run(['pdftotext','-layout',f,'-'],capture_output=True,text=True).stdout
    tot=0
    for ln in t.split('\n'):
        r=re.match(r'^.{60,}?\s(\d{2}/\d{2})\s{2,}(.+?)\s{2,}.*?(\d{1,3}(?:\.\d{3})*,\d{2})\s?([DC])\s*$',ln)
        if not r: continue
        d,desc,v,dc=r.groups(); desc=re.sub(r'\s{2,}',' ',desc).strip()
        pm=re.search(r'(\d{2}) DE (\d{2})',ln); parc=f'{pm.group(1)}/{pm.group(2)}' if pm else ''
        desc=re.sub(r'\s*\d{2} DE \d{2}.*','',desc)
        val=-num(v) if dc=='D' else num(v); tot+=val
        items.append(dict(cartao='Cartão Caixa Elo',pagamento=pag[m][0],data_compra=d,desc=desc,parcela=parc,valor=round(val,2)))
    print('caixa',m,round(tot,2),'esperado',-pag[m][1])
for fn,pg,esp in [('Nubank_2026-09-07.csv','2026-09-08',1535.56),('Nubank_2026-10-07.csv','2026-10-07',1791.29),('Nubank_2026-11-07.csv','2026-11-09',760.90)]:
    tot=0
    for r in csv.DictReader(open(D+fn,encoding='utf-8-sig')):
        if r['title'].startswith('Pagamento recebido'): continue
        t=r['title'];pm=re.search(r' - Parcela (\d+/\d+)',t);parc=pm.group(1) if pm else ''
        t=re.sub(r' - Parcela \d+/\d+','',t)
        v=-num(r['amount']);tot+=v
        d=r['date'];items.append(dict(cartao='Cartão Nubank',pagamento=pg,data_compra=f'{d[8:10]}/{d[5:7]}',desc=t,parcela=parc,valor=round(v,2)))
    print('nubank',fn,round(tot,2),'esperado',-esp)
json.dump(items,open('dados/cartoes.json','w'),ensure_ascii=False,indent=0)
for i in items: print(i['cartao'][7:],i['pagamento'],i['data_compra'],i['desc'],i['parcela'],i['valor'])

# ===== Cartão Nubank PESSOAL (pago por conta fora da base) → memória para ajuste do resultado
pes=[]
for fn,fech,mes in [('Nubank_2026-09-07_pessoal.csv','07/09/2026','2026-09'),('Nubank_2026-10-07_pessoal.csv','07/10/2026','2026-10'),('Nubank_2026-11-07_pessoal.csv','07/11/2026','2026-11')]:
    for r in csv.DictReader(open(D+fn,encoding='utf-8-sig')):
        if r['title'].startswith('Pagamento recebido'): continue
        t=r['title'];pm=re.search(r' - Parcela (\d+/\d+)',t);parc=pm.group(1) if pm else ''
        t=re.sub(r' - Parcela \d+/\d+','',t).replace('  - NuPay',' (NuPay)').strip()
        d=r['date'];pes.append(dict(fechamento=fech,mes_pagamento=mes,data_compra=f'{d[8:10]}/{d[5:7]}/{d[:4]}',desc=t,parcela=parc,valor=-num(r['amount'])))
json.dump(pes,open('dados/cartao_pessoal.json','w'),ensure_ascii=False,indent=0)
print('pessoal',len(pes),round(sum(p['valor'] for p in pes),2))
