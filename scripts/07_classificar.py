import pandas as pd,re
df=pd.read_pickle('dados/base.pkl')
# (id, condição: sinal 'E'/'S'/'*', campo, padrão regex), natureza, grupo, subcategoria, confiança, observação
R=[
# --- Não operacional
('R01','E','hist','CREDITO JUROS|CORRECAO MONETARIA|Rendimento','Não operacional','Rendimentos','Juros e correção da conta','alta','Rendimento automático do banco'),
('R02','E','fav','^TITULAR','Não operacional','Transferências próprias','Entre contas da titular','alta','Dinheiro dela vindo de outra conta'),
('R03','E','fav','^CONSORCIO_01','Não operacional','Consórcio','Recebimento anual do consórcio','alta','Resposta 7: consórcio que ela recebe uma vez por ano'),
('R04','S','fav','^CONSORCIO_01','Pessoal','Financiamentos','Consórcio (parcela)','média','Pagamento à mesma pessoa do consórcio'),
# --- Pessoal não recorrente (exceções)
('R05','S','fav','^FILHO_1','Pessoal','Não recorrente','Compra do carro','alta','Respostas 1, 25 e 28: R$ 8.000 em 22/09 = compra do carro + financiamento de setembro (dividido na planilha pelo valor da aba parametros)','valor==-8000'),
('R06','S','fav','^PESSOA_01','Pessoal','Não recorrente','Compra do carro','alta','Resposta 2: parte da compra do carro'),
('R07','S','fav','^FILHO_1','Pessoal','Não recorrente','Obra da casa','alta','Respostas 1, 27 e 28: R$ 3.785 em 19/11 = reembolso da obra + financiamento de novembro (dividido na planilha pelo valor da aba parametros)','valor==-3785'),
('R08','S','fav','^PESSOA_02','Pessoal','Não recorrente','Obra da casa','alta','Resposta 3: pedreiro'),
('R09','S','fav','^PESSOA_03|HOME CENTER','Pessoal','Não recorrente','Obra da casa','alta','Resposta 4: material de construção'),
# --- Pessoal: família
('R0A','S','fav','^FILHO_1','Pessoal','Financiamentos','Financiamento do outro carro (parte da titular)','alta','Resposta 28: repasse fixo de R$ 1.500/mês','valor==-1500'),
('R0B','S','fav','^PESSOA_04|^PESSOA_05','Pessoal','Não recorrente','Obra da casa','alta','Resposta 15: pedreiros'),
('R10','S','fav','^FILHO_1','Pessoal','Família','Filho 1','alta','Repasses do dia a dia ao filho'),
('R11','S','fav','^FILHO_2','Pessoal','Família','Filho · Filho 2','alta','Filho'),
('R12','S','fav','^PARENTE_01|^PARENTE_02','Pessoal','Família','Família · parentes','média','Mesmo sobrenome da titular'),
# --- Salão: equipe e fornecedores
('R20','S','fav','^PROFISSIONAL_01','Salão','Equipe','Manicure','alta','Resposta 6: é a manicure do salão'),
('R21','S','fav','^FORNECEDOR_01|^FORNECEDOR_02|^FORNECEDOR_03|^FORNECEDOR_04|^FORNECEDOR_05','Salão','Fornecedores','Fornecedores (Pix)','alta','Respostas 8 e 19'),
# --- Salão: insumos e revenda
('R30','S','fav','COSMETIC|RENOVAPELE|AMOR DE MAKE|VIVI NATURALIS|SORELLA|SOBRALMED|GOLFO IMPORT|TKSCOMERCIO|RJ COMERCIO|ARMARINHO|MIMO','Salão','Insumos e produtos','Cosméticos e materiais','média','Lojas de cosmético/beleza'),
('R31','S','fav','EMBALAGENS','Salão','Insumos e produtos','Embalagens e descartáveis','média',''),
('R32','S','fav','BOTICARIO','Salão','Revenda','Compras Boticário para clientes','alta','Resposta 9: compra com desconto e as clientes reembolsam (o reembolso entra junto com os Pix de clientes)'),
# --- Salão: impostos
('R40','S','fav','RECEITA FEDERAL|DAS-SIMPLES','Salão','Impostos','DAS MEI','média','Valor compatível com o DAS do MEI'),
# --- Contas compartilhadas casa × salão (rateio em parametros)
('R50','S','fav','NEOENERGIA','Salão','Ocupação','Energia (parte do salão)','média','Resposta 11: salão nos fundos da casa; conta única rateada pelo % da aba parametros','rateio:energia'),
('R51','S','fav','CAESB','Salão','Ocupação','Água (parte do salão)','média','Resposta 11: conta única rateada pelo % da aba parametros','rateio:agua'),
('R52','S','fav','^CLARO','Pessoal','Contas da casa','Celular da titular','alta','Resposta 11: plano de celular dela; a internet é paga pelo Filho 1'),
# --- Faturas
('R60','S','hist','Pagamento de fatura','Misto','Faturas de cartão','Fatura cartão Nubank','alta','Resposta 5: cartão dela, mistura salão e pessoal; sem detalhe das compras'),
('R61','S','fav','CARTOES CAIXA','Misto','Faturas de cartão','Fatura cartão Caixa Elo','alta','Resposta 5: mistura salão e pessoal; sem detalhe das compras'),
# --- Pessoal
('R70','S','fav','ATACADAO DIA|ATACADAO 350|QUEIJOS|SUPER|COMPER|LORD|ATAIDES|VAREJAO|CENTRAL DA CARNE|FONTE DE VIDA|MIRANDA|PESSOA_15|DELLICIAS|PAODEMEL|PESSOA_16|PESSOA_17|PESSOA_18$','Pessoal','Mercado','Supermercado e feira','média','Pode conter itens do salão (café, papel)'),
('R71','S','fav','IFD\\*','Pessoal','Alimentação','Delivery iFood (Filho 1, fins de semana)','alta','Resposta 13: gastos do Filho 1 nos fins de semana'),
('R72','S','fav','BURGUER|FOGAO GOIANO|GRANDE MURALHA|RESTAURANT|PIZZ|TSUNAGARI','Pessoal','Alimentação','Restaurantes','alta','Tsunagari = sushi do aniversário (resposta 10)'),
('R73','S','fav','POSTO','Pessoal','Transporte','Combustível','alta',''),
('R74','S','fav','DROGA|PHARMA','Pessoal','Saúde','Farmácia','alta',''),
('R75','S','fav','ACADEMIA','Pessoal','Saúde','Academia','alta',''),
('R76','S','fav','^CEA ','Pessoal','Compras','Vestuário','alta','C&A'),
('R77','S','fav','CASA OLIVE|DELTAPG','Pessoal','Casa','Utilidades','média',''),
('R78','S','fav','CARTORIO|OF DE NOTAS','Pessoal','Documentos','Cartório','alta','Possivelmente ligado ao carro'),
('R79','S','fav','PORTO S','Pessoal','Seguros','Seguro (Porto Seguro)','média',''),
('R80','S','fav','SEEC','Pessoal','Impostos pessoais','Secretaria de Economia DF (IPVA/IPTU)','média',''),
# --- A confirmar
('R90','S','fav','^PESSOA_06|^PESSOA_07|^PESSOA_08|^PESSOA_09|^PESSOA_10|^PESSOA_11|^PESSOA_12|^PESSOA_13|^PESSOA_14','Pessoal','Outros','Pix pessoais diversos','alta','Resposta 19: pessoal'),
('R91','S','*','.','A confirmar','Pix a pessoas','Pix a pessoas não identificadas','baixa','Pessoa física — prestador, família ou compra?'),
# --- Entradas
('R96','E','fav','IFOOD PAGO','Pessoal','Família','Reembolso do Filho 1 via iFood Pago','média','Respostas 13 e 16: ela não recebe do iFood; entradas vindas de conta iFood Pago tratadas como reembolso dos gastos do Filho 1'),
('R97','E','hist','DEPOSITO DINH','Salão','Receita','Dinheiro depositado','média','Depósito em espécie em lotérica'),
('R99','E','*','.','Salão','Receita','Pix de clientes','alta','Pix de pessoa física — atendimento no salão (inclui reembolsos de Boticário)'),
]
def match(r):
    for rule in R:
        rid,sg,campo,pat,nat,gr,sub,conf,obs=rule[:9]; extra=rule[9] if len(rule)>9 else ''
        if extra.startswith('valor==') and abs(r.valor-float(extra[7:]))>0.005: continue
        if extra.startswith('data==') and r.data.strftime('%Y-%m-%d')!=extra[6:]: continue
        if sg=='E' and r.valor<=0: continue
        if sg=='S' and r.valor>=0: continue
        txt=r.historico if campo=='hist' else (r.fav or '')
        if campo=='*' or re.search(pat,txt,re.I): return pd.Series([nat,gr,sub,conf,rid])
df[['natureza','grupo','subcategoria','confianca','regra']]=df.apply(match,axis=1)
# R99 alta só até R$ 600; acima vira média
m=(df.regra=='R99')&(df.valor>600); df.loc[m,'confianca']='média'
# R91 é coringa: listar
pd.set_option('display.width',200,'display.max_rows',200)
print(df[df.regra=='R91'][['conta','data','historico','fav','valor']].to_string())
print(df.groupby(['natureza','grupo']).valor.agg(['size','sum']).round(2))
df.to_pickle('dados/base_cls.pkl')
pd.DataFrame([list(x[:9])+[x[9] if len(x)>9 else ''] for x in R],columns=['regra','sentido','campo','padrao','natureza','grupo','subcategoria','confianca','observacao','condicao_extra']).to_pickle('dados/regras.pkl')

# ===== Faturas de cartão: troca o pagamento da fatura pelas compras dela (regime de caixa: data = dia do pagamento)
import json
RC=[
('C01','VIVO','Pessoal','Contas da casa','Celular pré-pago (Vivo Easy)','média','Recarga mensal fixa de R$ 50'),
('C02','ASA COSMETICOS|MODERNACO|GLOSSEX|BELEZAFORTE|MEGATOALHAS|CAROLA COSMETICOS','Salão','Insumos e produtos','Compras no cartão (cosméticos, toalhas)','média','Lojas de beleza/cosméticos'),
('C03','SUPERFITNESS|SUPLEME|VITTALNUT|MLABS','Pessoal','Saúde','Suplementos e fitness','média',''),
('C04','LUANAKIDS','Pessoal','Compras','Vestuário infantil','média',''),
('C09','USAFLEX|CIRNE','Pessoal','Compras','Calçados','média',''),
('C10','OTICA','Pessoal','Saúde','Ótica','alta',''),
('C05','MIXMETAISSANIT','Pessoal','Não recorrente','Obra da casa','média','Metais sanitários'),
('C06','CARTORIO','Pessoal','Documentos','Cartório','alta',''),
('C08','POUBELSTU|PEGUEPAY|AMAZONMKTPLC|LOJA_01|HITORK|BEEBLOOW|DESCUBRATESOUR|MBSHOPPI|XLCOMERCIO|SBLPERFUM|BETTERLIFE|MP MERCADOLIVRE','Salão','Insumos e produtos','Compras online (Shopee/Amazon/Mercado Livre)','alta','Resposta 21: produtos do salão'),
('C07','AJUSTE CREDITO','Não operacional','Ajustes','Ajuste de centavos do cartão','alta',''),
('C99','.','A confirmar','Compras no cartão','Compras no cartão a identificar','baixa','Loja online sem pista do que foi comprado'),
]
items=json.load(open('dados/cartoes.json'))
df['data_compra']=None
novas=[];drop=[]
for idx,r in df[df.regra.isin(['R60','R61'])].iterrows():
    dstr=r.data.strftime('%Y-%m-%d');cart='Cartão Nubank' if r.regra=='R60' else 'Cartão Caixa Elo'
    its=[i for i in items if i['pagamento']==dstr and i['cartao']==cart]
    assert its and abs(sum(i['valor'] for i in its)-r.valor)<0.005,(dstr,cart)
    drop.append(idx)
    for i in its:
        n=r.copy();n['historico']=f'Fatura {cart[7:]} · compra';n['favorecido']=i['desc']+(f" ({i['parcela']})" if i['parcela'] else '')
        n['fav']=i['desc'].upper();n['valor']=i['valor'];n['saldo_extrato']=None;n['data_compra']=i['data_compra']+'/2026'
        for cid,pat,nat,gr,sub,conf,obs in RC:
            if re.search(pat,i['desc'],re.I): n['natureza'],n['grupo'],n['subcategoria'],n['confianca'],n['regra']=nat,gr,sub,conf,cid;break
        novas.append(n)
df=pd.concat([df.drop(drop),pd.DataFrame(novas)]).sort_values(['data','conta']).reset_index(drop=True)
print('após faturas:',len(df),'linhas');print(df[df.regra.str.startswith('C')].groupby(['natureza','grupo']).valor.agg(['size','sum']).round(2))
df.to_pickle('dados/base_cls.pkl')
rg=pd.read_pickle('dados/regras.pkl')
rg=pd.concat([rg,pd.DataFrame([[c,'S','fatura',p,nat,g,s,cf,o,'só itens de fatura'] for c,p,nat,g,s,cf,o in RC],columns=rg.columns)],ignore_index=True)
rg=rg[~rg.regra.isin(['R60','R61'])]
rg.to_pickle('dados/regras.pkl')
# cartão pessoal (memória)
RP=[('P01','GLOSSEX|ASA COSMETICOS|JFCOSMETICOS','Salão','Insumos e produtos','Cosméticos no cartão pessoal','média','Lojas de cosmético (mesmas do cartão PJ)'),
    ('P02','SHEIN','Pessoal','Compras','Vestuário (Shein)','média',''),
    ('P03','GOOGLE ONE','Pessoal','Assinaturas','Google One','alta',''),
    ('P99','.','A confirmar','Cartão pessoal','Compra a identificar','baixa','')]
cp=pd.DataFrame(json.load(open('dados/cartao_pessoal.json')))
def _m(t):
    for rid,pat,nat,gr,sub,conf,obs in RP:
        if re.search(pat,t,re.I): return pd.Series([nat,gr,sub,conf,rid])
cp[['natureza','grupo','subcategoria','confianca','regra']]=cp.desc.apply(_m)
cp.to_pickle('dados/cartao_pessoal.pkl')
print(cp.groupby(['mes_pagamento','natureza']).valor.sum().round(2))
rg=pd.concat([rg,pd.DataFrame([[c,'S','cartão pessoal',p,nat,g,s_,cf,o,'só aba cartao_pessoal'] for c,p,nat,g,s_,cf,o in RP],columns=rg.columns)],ignore_index=True)
rg.to_pickle('dados/regras.pkl')
