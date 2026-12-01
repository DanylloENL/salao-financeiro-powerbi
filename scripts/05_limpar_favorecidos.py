import pandas as pd,re
df=pd.read_pickle('dados/base.pkl')
H=['CRED PIX CHAVE','DEB PIX CHAVE','DEB PIX QR COD DIN','DEB PIX QR COD EST','COMPRA CARTAO DEBITO','CREDITO JUROS','CORRECAO MONETARIA','DEPOSITO DINH LOTERICO','PIX RECEBIDO DADOS CONTA','PAGAMENTO DE BOLETO','PAGAMENTO AGUA','PAGAMENTO ORGAO GOVERNO']
def fix(r):
    if r.conta!='Caixa PF': return r.historico, r.favorecido.strip()
    full=(r.historico+' '+r.favorecido).strip()
    h=next((x for x in sorted(H,key=len,reverse=True) if full.startswith(x)),r.historico)
    f=full[len(h):].strip()
    f=re.split(r'\s+(?:[\*#¥%]|[a-z]{1,3}\s?\d{3}\.|\d{3}\.\d{3}\*|\*\*)',f)[0][:18].strip()
    return h,f
df[['historico','favorecido']]=df.apply(lambda r: pd.Series(fix(r)),axis=1)
df['fav']=df.favorecido.str.upper().str.normalize('NFKD').str.encode('ascii','ignore').str.decode('ascii').str.replace(r'^\d{2}\.\d{3}\.\d{3}\s+','',regex=True).str[:18].str.strip()
df.to_pickle('dados/base.pkl')
print(df.groupby(['conta','historico']).valor.agg(['size','sum']))
e=df[df.valor>0]
g=e.groupby('fav').agg(n=('valor','size'),tot=('valor','sum'),mx=('valor','max'),contas=('conta',lambda s:','.join(sorted(set(s))))).sort_values('tot',ascending=False)
pd.set_option('display.max_rows',500,'display.width',200)
print(g.to_string())
