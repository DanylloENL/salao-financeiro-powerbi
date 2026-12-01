import json,re,pandas as pd
c=json.load(open('caixa.json'));n=json.load(open('nubank.json'))
R=[]
for i,r in enumerate(c):
    mid=r['mid']
    hist=re.match(r'^(CRED PIX CHAVE|DEB PIX CHAVE|DEB PIX QR COD DIN|DEB PIX QR COD|CRED PIX QR COD|COMPRA CARTAO DEBITO|CREDITO JUROS|CORRECAO MONETARIA|[A-Z ]+?)(?= [A-Z0-9][a-z0-9]| \d|$)',mid)
    h=hist.group(1) if hist else mid
    rest=mid[len(h):].strip()
    doc=re.search(r'[\*#][\*\w#_ ]*\d{3}\.\d{3}[/\d]*[\*\w ]*$|\*\*\d{3}\.\d{3}/0\*\*\*$',rest)
    fav=rest[:doc.start()].strip() if doc else rest
    R.append(dict(conta='Caixa PF',data=r['data'],hora=r['hora'],nr_doc=r['doc'],historico=h,favorecido=fav,doc_mask=(doc.group(0).strip() if doc else ''),valor=round(r['valor'],2),saldo_extrato=r['saldo']))
for r in n:
    desc=r['desc'];fav=re.split(r' - (?:•|\d{2}\.\d{3})',desc)[0].strip()
    cp=re.search(r'(•••\.?\s?\d{3}\.\d{3}-••|\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2})',desc)
    R.append(dict(conta='Nubank PJ',data=r['data'],hora='',nr_doc='',historico=r['tipo'],favorecido=fav,doc_mask=(cp.group(0) if cp else ''),valor=round(r['valor'],2),saldo_extrato=None,detalhe=desc))
for d,v in json.load(open('dados/nubank_rend.json')).items():
    R.append(dict(conta='Nubank PJ',data=d,hora='',nr_doc='',historico='Rendimento líquido',favorecido='Nubank',doc_mask='',valor=v,saldo_extrato=None))
df=pd.DataFrame(R);df['data']=pd.to_datetime(df.data,dayfirst=True)
df.to_pickle('base.pkl');print(len(df))
g=df.assign(e=df.valor.clip(lower=0),s=df.valor.clip(upper=0)).groupby(['conta','historico','favorecido']).agg(n=('valor','size'),ent=('e','sum'),sai=('s','sum')).reset_index().sort_values(['conta','historico','sai','ent'])
pd.set_option('display.width',250,'display.max_rows',500,'display.max_colwidth',45)
print(g[g.sai<0].sort_values('sai').to_string())
