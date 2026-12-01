import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment,Border,Side
from openpyxl.worksheet.table import Table,TableStyleInfo
from openpyxl.utils import get_column_letter as L
from openpyxl.comments import Comment
df=pd.read_pickle('dados/base_cls.pkl').sort_values(['data','conta','hora']).reset_index(drop=True)
rg=pd.read_pickle('dados/regras.pkl')
df['vform']=None;df['rid']=''
exp=[]
for _,r in df.iterrows():
    if r.regra in('R05','R07'):
        a=r.copy();a['grupo']='Financiamentos';a['subcategoria']='Financiamento do outro carro (parte da titular)';a['vform']=('FIN','$C$12');exp.append(a)
        b=r.copy();b['vform']=('CASA',None);b['saldo_extrato']=None;exp.append(b)
    elif r.regra in('R50','R51'):
        par='$E$5' if r.regra=='R50' else '$E$6'
        a=r.copy();a['vform']=('SAL',par);exp.append(a)
        b=r.copy();b['natureza']='Pessoal';b['grupo']='Contas da casa';b['subcategoria']=('Energia' if r.regra=='R50' else 'Água')+' (parte da casa)';b['vform']=('CASA',par);b['saldo_extrato']=None;exp.append(b)
    else: exp.append(r)
df=pd.DataFrame(exp).reset_index(drop=True)
MES={9:'set/2026',10:'out/2026',11:'nov/2026'}
DS=['seg','ter','qua','qui','sex','sáb','dom']
F='Arial';f=lambda **k:Font(name=F,size=k.pop('size',10),**k)
HEAD=PatternFill('solid',fgColor='1F3A5F');SUB=PatternFill('solid',fgColor='E8EEF5');YEL=PatternFill('solid',fgColor='FFF2CC')
BRL='#,##0.00;-#,##0.00;"-"'
thin=Side(style='thin',color='B7C4D4')
wb=Workbook()
# ---------------- resumo (first sheet)
rs=wb.active;rs.title='resumo_salao'
# ---------------- base_analitica
ba=wb.create_sheet('base_analitica')
cols=['id','conta','data','hora','ano_mes','mes','dia_semana','historico_banco','favorecido','entrada','saida','valor','natureza','grupo','subcategoria','confianca','regra','saldo_extrato','data_compra_cartao']
ba.append(cols)
for i,r in df.iterrows():
    n=i+2
    ba.append([i+1,r.conta,r.data.to_pydatetime(),r.hora or None,f'=YEAR(C{n})&"-"&TEXT(MONTH(C{n}),"00")',MES[r.data.month],DS[r.data.weekday()],r.historico,r.favorecido,
               f'=IF(L{n}>0,L{n},0)',f'=IF(L{n}<0,-L{n},0)',(float(r.valor) if r.vform is None else (f'=-parametros!{r.vform[1]}' if r.vform[0]=='FIN' else f'=-MIN(parametros!{r.vform[1]},{-r.valor})' if r.vform[0]=='SAL' else f'={r.valor}-L{n-1}')),r.natureza,r.grupo,r.subcategoria,r.confianca,r.regra,(None if pd.isna(r.saldo_extrato) else float(r.saldo_extrato)),(pd.to_datetime(r.data_compra,dayfirst=True).to_pydatetime() if isinstance(r.data_compra,str) else None)])
N=len(df)+1
for c in ba[1]: c.font=f(b=True,color='FFFFFF');c.fill=HEAD;c.alignment=Alignment(horizontal='center')
for row in ba.iter_rows(min_row=2,max_row=N):
    for c in row: c.font=f()
    row[2].number_format='dd/mm/yyyy'
    for k in (9,10,11,17): row[k].number_format=BRL
    row[18].number_format='dd/mm/yyyy'
    row[11].font=f(color='0000FF')
t=Table(displayName='fLancamentos',ref=f'A1:{L(len(cols))}{N}');t.tableStyleInfo=TableStyleInfo(name='TableStyleLight9',showRowStripes=True);ba.add_table(t)
for i,w in enumerate([6,11,11,9,9,9,6,26,30,11,11,11,15,22,32,10,7,12,12],1): ba.column_dimensions[L(i)].width=w
ba.freeze_panes='A2'
ba['L1'].comment=Comment('Valor do extrato (positivo = entrada, negativo = saída). Entrada/saída e ano_mes são fórmulas sobre esta coluna.','Claude')
# helper ranges
A=lambda col:f"base_analitica!${col}$2:${col}${N}"
# ---------------- base_sintetica
bs=wb.create_sheet('base_sintetica')
df['ano_mes']=df.data.dt.strftime('%Y-%m')
combos=df.groupby(['ano_mes','natureza','grupo','subcategoria']).size().reset_index()[['ano_mes','natureza','grupo','subcategoria']]
bs.append(['ano_mes','natureza','grupo','subcategoria','qtd_lancamentos','entradas','saidas','liquido'])
for i,r in combos.iterrows():
    n=i+2;crit=f'{A("E")},A{n},{A("M")},B{n},{A("N")},C{n},{A("O")},D{n}'
    bs.append([r.ano_mes,r.natureza,r.grupo,r.subcategoria,f'=COUNTIFS({crit})',f'=SUMIFS({A("J")},{crit})',f'=SUMIFS({A("K")},{crit})',f'=F{n}-G{n}'])
M=len(combos)+1
for c in bs[1]: c.font=f(b=True,color='FFFFFF');c.fill=HEAD
for row in bs.iter_rows(min_row=2,max_row=M):
    for c in row: c.font=f()
    for k in (5,6,7): row[k].number_format=BRL
t=Table(displayName='fSintetica',ref=f'A1:H{M}');t.tableStyleInfo=TableStyleInfo(name='TableStyleLight9',showRowStripes=True);bs.add_table(t)
for i,w in enumerate([10,15,24,36,15,13,13,13],1): bs.column_dimensions[L(i)].width=w
bs.freeze_panes='A2'
# ---------------- resumo_salao
rs.sheet_view.showGridLines=False
rs['B2']='Salão · controle financeiro';rs['B2'].font=f(b=True,size=16,color='1F3A5F')
rs['B3']='Contas: Caixa (PF, poupança) e Nubank (PJ/MEI) · 01/09 a 20/11/2026 nas duas contas';rs['B3'].font=f(color='666666',italic=True)
meses=['2026-09','2026-10','2026-11']
hdr=['', 'set/2026','out/2026','nov/2026 (até 20/11)','Total']
r0=5
for j,h in enumerate(hdr):
    c=rs.cell(r0,2+j,h);c.font=f(b=True,color='FFFFFF');c.fill=HEAD;c.alignment=Alignment(horizontal='center' if j else 'left')
rs.cell(r0+1,2,'Linha de referência: ano_mes →').font=f(color='999999',size=8)
for j,m in enumerate(meses): c=rs.cell(r0+1,3+j,m);c.font=f(color='999999',size=8);c.alignment=Alignment(horizontal='center')
def S(nat,gr=None,col='L',k=None):
    s=f'SUMIFS({A(col)},{A("E")},{k},{A("M")},"{nat}"'
    if gr: s+=f',{A("N")},"{gr}"'
    return s+')'
lines=[
 ('RESULTADO DO SALÃO','sec',None),
 ('Receita bruta','f',lambda k:'='+S('Salão','Receita',k=k)),
 ('(−) Equipe (manicure)','f',lambda k:'='+S('Salão','Equipe',k=k)),
 ('(−) Fornecedores','f',lambda k:'='+S('Salão','Fornecedores',k=k)),
 ('(−) Insumos e produtos','f',lambda k:'='+S('Salão','Insumos e produtos',k=k)),
 ('(−) Revenda Boticário','f',lambda k:'='+S('Salão','Revenda',k=k)),
 ('(−) Ocupação (parte do salão em luz e água)','f',lambda k:'='+S('Salão','Ocupação',k=k)),
 ('(−) Impostos (DAS MEI)','f',lambda k:'='+S('Salão','Impostos',k=k)),
 ('Resultado operacional','tot','RO'),
 ('Margem operacional','pct','MG'),
 ('AJUSTE · SALÃO PAGO PELO CARTÃO PESSOAL (fora das contas)','sec',None),
 ('(−) Insumos pagos no cartão Nubank pessoal','f',lambda k:f'=SUMIFS(cartao_pessoal!$F:$F,cartao_pessoal!$B:$B,{k},cartao_pessoal!$G:$G,"Salão")'),
 ('Resultado do salão ajustado','tot','RA'),
 ('Margem ajustada','pct2','MA'),
 ('FORA DO RESULTADO','sec',None),
 ('Gastos pessoais do dia a dia','f',lambda k:'='+S('Pessoal',k=k)+'-'+S('Pessoal','Não recorrente',k=k)),
 ('   dos quais: família (filhos e parentes)','sub',lambda k:'='+S('Pessoal','Família',k=k)),
 ('Gastos não recorrentes (carro e obra)','f',lambda k:'='+S('Pessoal','Não recorrente',k=k)),
 ('A confirmar (compras no cartão a identificar)','f',lambda k:'='+S('A confirmar',k=k)),
 ('Não operacional (consórcio, rendimentos, transf. próprias)','f',lambda k:'='+S('Não operacional',k=k)),
 ('Variação de caixa','tot','VC'),
 ('Variação de caixa sem carro e obra','tot2','VR'),
 ('CONFERÊNCIA COM OS EXTRATOS','sec',None),
 ('Saldo inicial (Caixa + Nubank)','in',[10269.16+6622.40,7155.80+5034.10,7081.21+5771.37]),
 ('Saldo final (Caixa + Nubank)','in',[7155.80+5034.10,7081.21+5771.37,2532.90+7580.88]),
 ('Diferença (deve ser zero)','chk',None),
]
pos={};r=r0+2
for lab,tp,arg in lines:
    rs.cell(r,2,lab).font=f(b=tp in('sec','tot'),color='1F3A5F' if tp=='sec' else '000000',italic=(tp=='sub'))
    if tp=='sec':
        for j in range(5): rs.cell(r,2+j).fill=SUB
    for j in range(3):
        col=L(3+j);k=f'{col}${r0+1}';c=rs.cell(r,3+j)
        if tp in('f','sub'): c.value=arg(k)
        elif tp=='tot' and arg=='RO': c.value=f'=SUM({col}{pos["Receita bruta"]}:{col}{pos["(−) Impostos (DAS MEI)"]})'
        elif tp=='tot' and arg=='VC': c.value=f'={col}{pos["Resultado operacional"]}+{col}{pos["Gastos pessoais do dia a dia"]}+SUM({col}{pos["Gastos não recorrentes (carro e obra)"]}:{col}{pos["Não operacional (consórcio, rendimentos, transf. próprias)"]})'
        elif tp=='tot' and arg=='RA': c.value=f'={col}{pos["Resultado operacional"]}+{col}{pos["(−) Insumos pagos no cartão Nubank pessoal"]}'
        elif tp=='pct2': c.value=f'=IF({col}{pos["Receita bruta"]}=0,0,{col}{pos["Resultado do salão ajustado"]}/{col}{pos["Receita bruta"]})'
        elif tp=='tot2': c.value=f'={col}{pos["Variação de caixa"]}-{col}{pos["Gastos não recorrentes (carro e obra)"]}'
        elif tp=='pct': c.value=f'=IF({col}{pos["Receita bruta"]}=0,0,{col}{pos["Resultado operacional"]}/{col}{pos["Receita bruta"]})'
        elif tp=='in': c.value=round(arg[j],2);c.font=f(color='0000FF')
        elif tp=='chk': c.value=f'=ROUND({col}{pos["Saldo inicial (Caixa + Nubank)"]}+{col}{pos["Variação de caixa"]}-{col}{pos["Saldo final (Caixa + Nubank)"]},2)'
        if tp!='in' and tp!='sec': c.font=f(b=(tp=='tot'),italic=(tp in('sub','tot2')))
        c.number_format='0.0%' if tp in('pct','pct2') else BRL
    # total column
    c=rs.cell(r,7)
    if tp in('f','sub','tot','tot2'): c.value=f'=SUM(C{r}:E{r})';c.font=f(b=(tp=='tot'),italic=(tp in('sub','tot2')));c.number_format=BRL
    elif tp=='pct': c.value=f'=IF(G{pos["Receita bruta"]}=0,0,G{pos["Resultado operacional"]}/G{pos["Receita bruta"]})';c.number_format='0.0%'
    elif tp=='pct2': c.value=f'=IF(G{pos["Receita bruta"]}=0,0,G{pos["Resultado do salão ajustado"]}/G{pos["Receita bruta"]})';c.number_format='0.0%'
    elif tp=='in' and 'inicial' in lab: c.value=f'=C{r}';c.number_format=BRL
    elif tp=='in': c.value=f'=E{r}';c.number_format=BRL
    elif tp=='chk': c.value=f'=ROUND(G{pos["Saldo inicial (Caixa + Nubank)"]}+G{pos["Variação de caixa"]}-G{pos["Saldo final (Caixa + Nubank)"]},2)';c.number_format=BRL
    if tp=='tot':
        for j in range(6): rs.cell(r,2+j).border=Border(top=thin)
    pos[lab]=r;r+=1
# fix total col header
rs.cell(r0,7).value='Total';rs.cell(r0,6).value=None
for j,h in enumerate(['set/2026','out/2026','nov/2026 (até 20/11)']): rs.cell(r0,3+j).value=h
rs.cell(r0,6).fill=PatternFill(None)
# move: columns C,D,E are months, G total; clear F
for rr in range(r0,r): rs.cell(rr,6).value=None
r+=1
notes=['Notas',
 '• Nubank PJ: extrato completo de 01/09 a 25/11 (recebido em 25/11); a base usa até 20/11, mesmo corte da Caixa.',
 '• Novembro vai até 20/11 (data de emissão dos extratos).',
 '• Caixa: data do lançamento = data da transação; juros e Pix de fim de semana que a Caixa só contabiliza no dia útil seguinte ficam no dia em que ocorreram.',
 '• Saldos em azul = digitados a partir dos extratos. Todo o resto é fórmula sobre base_analitica.',
 '• Luz e água vêm numa conta só (salão nos fundos da casa): a parte do salão é o valor mensal fixo da aba parametros. O restante da conta vai para Pessoal › Contas da casa.',
 '• Revenda Boticário: a compra está como custo; o reembolso das clientes entra junto com os Pix de clientes na receita.',
 '• Ajuste do cartão pessoal: compras do salão no cartão Nubank pessoal, pago por uma conta fora da base. Não entram na variação de caixa, só no resultado ajustado. Fatura de 07/11 considerada paga em novembro.',
 '• Faturas de cartão (Caixa Elo e Nubank): o pagamento de cada fatura foi trocado pelas compras dela, na data do pagamento (regime de caixa). A data da compra está na coluna data_compra_cartao.']
for i,t_ in enumerate(notes):
    c=rs.cell(r+i,2,t_);c.font=f(b=(i==0),color='444444',size=9)
rs.column_dimensions['A'].width=2;rs.column_dimensions['B'].width=54
for col in 'CDE': rs.column_dimensions[col].width=17
rs.column_dimensions['F'].width=2;rs.column_dimensions['G'].width=17
rs.cell(r0,7).font=f(b=True,color='FFFFFF');rs.cell(r0,7).fill=HEAD;rs.cell(r0,7).alignment=Alignment(horizontal='center')
for j in range(5):
    if rs.cell(pos['RESULTADO DO SALÃO'],2+j).fill==SUB: pass
for sec in ('RESULTADO DO SALÃO','AJUSTE · SALÃO PAGO PELO CARTÃO PESSOAL (fora das contas)','FORA DO RESULTADO','CONFERÊNCIA COM OS EXTRATOS'):
    for col in (6,7): rs.cell(pos[sec],col).fill=SUB
    rs.cell(pos[sec],6).fill=PatternFill(None)
# ---------------- pendencias
from openpyxl import load_workbook as _lw
_old=_lw('dados/v5_in.xlsx')['pendencias']
pe=wb.create_sheet('pendencias')
pe.append(['#','tema','pergunta original','resposta da titular','como ficou na base','status'])
dec={1:'R$ 8.000 → R$ 1.500 Financiamento de setembro + restante Compra do carro; R$ 3.785 → R$ 1.500 Financiamento de novembro + restante Obra; 16/10 R$ 1.500 → Financiamento; demais Pix → Família',
2:'Pessoal › Não recorrente › Compra do carro',3:'Pessoal › Não recorrente › Obra da casa',4:'Pessoal › Não recorrente › Obra da casa (Home Center também)',
5:'Faturas abertas compra a compra (25/11): 3 Caixa Elo + Nubank de 07/10 e 07/11; cada compra classificada (regras C01–C99)',6:'Salão › Equipe › Manicure',7:'Entrada: Não operacional › Consórcio; Pix de R$ 205: Pessoal › Consórcio (parcela)',
8:'Fornecedor 01, Fornecedor 02, Fornecedor 03 e Fornecedor 04 → Salão › Fornecedores; Pessoa 04 e Pessoa 05 → item 15',9:'Salão › Revenda (custo); reembolso entra na receita',
10:'Pessoal › Alimentação',11:'Luz e água: parte fixa do salão (aba parametros); Claro → Pessoal › Contas da casa',12:'Receita (cliente)',
13:'Compras IFD* (delivery) → Pessoal › Alimentação',14:'Sem mudança na base: a classificação é por lançamento, não por conta',
15:'Pessoal › Não recorrente › Obra da casa',
16:'Saiu da receita (−R$ 1.730). Como é dinheiro que ENTROU vindo de uma conta iFood Pago, ficou como Pessoal › Família › Reembolso do Filho 1. Confirmar se a conta iFood Pago é sua',
17:'Aba parametros agora em R$/mês: conta média informada (luz R$ 650, água R$ 111) e valor fixo do salão por mês (célula amarela)',
18:'Recebidas em 25/11 e conferidas: os totais batem centavo por centavo com os pagamentos. Fatura Nubank de 07/09 foi paga em 08/09 por conta fora da base (provavelmente o Nubank pessoal)',
19:'Fornecedor 05 → Salão › Fornecedores; demais → Pessoal › Outros',
20:'Corrigido em 25/11: o repasse é R$ 1.500/mês. R$ 1.500 de 16/10 → Financiamento; R$ 1.531 (Nubank PJ) → Família'}
dec[21]='Todas as compras online dos cartões → Salão › Insumos e produtos (regra C08)'
dec[22]='Vieram as 3 faturas do CARTÃO Nubank pessoal (07/09, 07/10, 07/11) → aba cartao_pessoal + ajuste no resumo. O extrato da CONTA pessoal ainda falta (ver 23)'
st={16:'parcial',17:'parcial',22:'parcial'}
for row in _old.iter_rows(min_row=2,max_row=23,values_only=True):
    i=row[0]
    if i is None or not isinstance(i,int): continue
    pe.append([i,row[1],row[2],row[3],dec[i],st.get(i,'resolvida')])
_cp=pd.read_pickle('dados/cartao_pessoal.pkl');_u=_cp[_cp.natureza=='A confirmar'].groupby('desc').valor.sum().sort_values()
_lst='; '.join(f"{k} R$ "+f"{-v:,.2f}".translate(str.maketrans(',.','.,')) for k,v in _u.items())
pe.append([23,'Extrato Nubank PJ de 01/09 a 21/09','A conta pessoal do Nubank não tem movimentação relevante; o que faltava era o início de setembro do Nubank PJ','Extrato PJ completo 01/09–25/11 enviado em 25/11','Trecho 22/09–20/11 idêntico ao anterior; 45 lançamentos novos de 01–21/09 entraram na base, inclusive a fatura PJ de 07/09 (R$ 1.535,56) aberta compra a compra','resolvida'])
pe.append([25,'Pix de R$ 750 ao Filho 1 (15/09, Nubank PJ)','Apareceu no trecho novo de setembro. É o financiamento do carro de setembro ou outra coisa?','O financiamento de setembro está junto com os R$ 8.000 de 22/09','R$ 8.000 dividido: R$ 1.500 → Financiamentos (valor na aba parametros) e o restante → Compra do carro. Os R$ 750 seguem em Família','resolvida'])
pe.append([26,'Fatura do cartão pessoal','Os pagamentos do cartão Nubank pessoal (R$ 1.278 em 08/09, R$ 1.186 em 07/10) não saem da Caixa nem do PJ. Quem paga? (débito automático em outra conta, você, Filho 1?)','Ela paga pela conta pessoal do Nubank, onde sempre deixa dinheiro','Mantido como ajuste à parte (aba cartao_pessoal): o dinheiro sai de uma conta fora da base','resolvida'])
pe.append([24,'Cartão pessoal · compras sem pista','O que são estas compras do cartão pessoal? (salão, pessoal ou revenda)',None,'Hoje em A confirmar (aba cartao_pessoal): '+_lst,'aberta'])
for c in pe[1]: c.font=f(b=True,color='FFFFFF');c.fill=HEAD
for row in pe.iter_rows(min_row=2,max_row=pe.max_row):
    for c in row: c.font=f();c.alignment=Alignment(wrap_text=True,vertical='top')
    if row[5].value in('aberta','parcial'): row[3].fill=YEL
    row[5].font=f(b=True,color={'resolvida':'2E7D32','parcial':'B26A00','aberta':'C62828'}[row[5].value])
for i,w in enumerate([4,24,46,46,46,10],1): pe.column_dimensions[L(i)].width=w
pe.freeze_panes='A2'
# ---------------- parametros
pa=wb.create_sheet('parametros')
pa['B2']='Parâmetros de rateio · luz e água (conta única casa + salão)';pa['B2'].font=f(b=True,size=13,color='1F3A5F')
hd=['Conta','Faixa mensal informada','Conta média do mês (R$)','Parte do salão por mês (R$)','% do salão na conta média','Origem']
for j,h in enumerate(hd): c=pa.cell(4,2+j,h);c.font=f(b=True,color='FFFFFF');c.fill=HEAD;c.alignment=Alignment(wrap_text=True,vertical='center')
rows_=[('Energia (Neoenergia)','R$ 600 a 700','=AVERAGE(600,700)',195),('Água (Caesb)','R$ 99 a 123','=AVERAGE(99,123)',33)]
for k,(n_,fx,av,sal) in enumerate(rows_):
    r_=5+k
    pa.cell(r_,2,n_);pa.cell(r_,3,fx);pa.cell(r_,4,av);pa.cell(r_,5,sal);pa.cell(r_,6,f'=IF(D{r_}=0,0,E{r_}/D{r_})')
    pa.cell(r_,7,'Faixa: resposta 17 (Filho 1). Parte do salão: ponto de partida = 30% da conta média; ajuste quando tiver uma estimativa melhor.')
    for c_ in range(2,8): pa.cell(r_,c_).font=f();pa.cell(r_,c_).alignment=Alignment(wrap_text=True,vertical='top')
    pa.cell(r_,4).number_format=BRL;pa.cell(r_,5).number_format=BRL;pa.cell(r_,6).number_format='0%'
    pa.cell(r_,5).fill=YEL;pa.cell(r_,5).font=f(color='0000FF')
pa['B8']='Edite só as células amarelas. Em cada conta paga, o salão fica com esse valor fixo e o restante vai para Pessoal › Contas da casa.';pa['B8'].font=f(italic=True,color='666666',size=9)
pa['B9']='Ideia para estimar: listar os equipamentos do salão (secador, chapinha, autoclave, lavatório) × horas de uso por mês × potência — dá uma estimativa de kWh bem razoável.';pa['B9'].font=f(italic=True,color='666666',size=9)
pa['B11']='Outros parâmetros';pa['B11'].font=f(b=True,size=13,color='1F3A5F')
pa['B12']='Repasse mensal do financiamento (R$)';pa['C12']=1500;pa['D12']='Valor fixo repassado todo mês para o financiamento. Usado para separar o financiamento de dentro de Pix que juntavam dois pagamentos (o restante vai para carro ou obra).'
pa['C12'].number_format=BRL;pa['C12'].fill=YEL;pa['C12'].font=f(color='0000FF')
for c_ in ('B12','D12'): pa[c_].font=f();pa[c_].alignment=Alignment(wrap_text=True,vertical='top')
pa.merge_cells('D12:G12');pa.row_dimensions[12].height=45
for col,w in zip('BCDEFG',[22,20,16,16,14,60]): pa.column_dimensions[col].width=w
pa.row_dimensions[4].height=30
# ---------------- cartao_pessoal
cpw=wb.create_sheet('cartao_pessoal')
_cp=pd.read_pickle('dados/cartao_pessoal.pkl')
cpw.append(['fechamento_fatura','ano_mes_pagamento','data_compra','descricao','parcela','valor','natureza','grupo','subcategoria','confianca','regra'])
for _,r in _cp.iterrows():
    cpw.append([pd.to_datetime(r.fechamento,dayfirst=True).to_pydatetime(),r.mes_pagamento,pd.to_datetime(r.data_compra,dayfirst=True).to_pydatetime(),r.desc,r.parcela,float(r.valor),r.natureza,r.grupo,r.subcategoria,r.confianca,r.regra])
for c in cpw[1]: c.font=f(b=True,color='FFFFFF');c.fill=HEAD
for row in cpw.iter_rows(min_row=2,max_row=cpw.max_row):
    for c in row: c.font=f()
    row[0].number_format='dd/mm/yyyy';row[2].number_format='dd/mm/yyyy';row[5].number_format=BRL;row[5].font=f(color='0000FF')
t=Table(displayName='fCartaoPessoal',ref=f'A1:K{cpw.max_row}');t.tableStyleInfo=TableStyleInfo(name='TableStyleLight9',showRowStripes=True);cpw.add_table(t)
for i,w in enumerate([12,12,12,32,8,11,13,20,28,10,7],1): cpw.column_dimensions[L(i)].width=w
cpw.freeze_panes='A2'
_n=cpw.max_row+2
cpw.cell(_n,1,'Cartão Nubank pessoal da titular (faturas de 07/09, 07/10 e 07/11). Pago por conta fora da base: não entra na conferência de caixa, só no ajuste do resultado no resumo.').font=f(italic=True,color='666666',size=9)
# ---------------- regras
re_=wb.create_sheet('regras_classificacao')
re_.append(list(rg.columns)+['lancamentos'])
for i,r in rg.iterrows():
    re_.append(list(r.values)+[f'=COUNTIFS({A("Q")},A{i+2})'])
for c in re_[1]: c.font=f(b=True,color='FFFFFF');c.fill=HEAD
for row in re_.iter_rows(min_row=2,max_row=len(rg)+1):
    for c in row: c.font=f()
for i,w in enumerate([7,8,7,46,15,22,34,10,48,11],1): re_.column_dimensions[L(i)].width=w
re_.cell(len(rg)+3,1,'Ordem importa: a primeira regra que bate define a classificação. sentido E = entrada, S = saída. R91 e R99 são as regras padrão (coringa).').font=f(italic=True,color='666666',size=9)
wb.save('saida/Fechamento do salão - set a nov 2026.xlsx')
print('ok',N,M)
