# Controle financeiro de um salão de beleza (MEI) · Python, Excel e Power BI

> O salão dá lucro? E se dá, por que o dinheiro não sobra?

Projeto de análise financeira feito para um negócio real: um salão de beleza que funciona há mais de 13 anos nos fundos da casa da dona, registrado como MEI. As contas bancárias são usadas ao mesmo tempo para o salão e para a casa, então ninguém sabia dizer quanto o salão realmente gerava.

![Visão geral](prints/01_visao_geral.png)

---

## 1. O problema

- **Duas contas misturadas:** uma conta pessoal (Caixa) e uma conta PJ (Nubank). As duas recebem Pix de clientes e as duas pagam mercado, família, financiamento e obra.
- **Cartões de crédito** que misturam compras do salão e compras pessoais.
- **Nenhum controle:** a percepção da dona era de que "o dinheiro some".

**Perguntas de negócio**
1. O salão dá lucro? Quanto sobra de cada R$ 100 faturados?
2. Por que o caixa caiu no período?
3. Para onde vai o dinheiro do dia a dia, e quanto é compromisso fixo?

## 2. Os dados

| Fonte | Formato | Período |
|---|---|---|
| Extrato Caixa (conta pessoal) | PDF **em imagem**, lido com OCR | set a nov/2026 |
| Extrato Nubank (conta PJ) | PDF com texto | set a nov/2026 |
| Faturas de cartão (Caixa Elo, Nubank PJ e Nubank pessoal) | PDF e CSV | 3 faturas de cada |

**Resultado:** 629 lançamentos classificados, de 01/09 a 20/11/2026.

## 3. Como foi feito

```
PDF / CSV  →  Python (OCR, leitura, limpeza, classificação)  →  Excel em camadas  →  Power BI
```

### 3.1 Extração e validação (Python)
- **OCR do extrato da Caixa:** o PDF era imagem. Cada linha lida foi **conferida pelo saldo do próprio extrato**: saldo anterior + valor = saldo da linha. A cadeia fechou de ponta a ponta, sem nenhuma quebra.
- **Extratos com dias repetidos:** a Caixa lança o fim de semana no dia útil seguinte, então os arquivos de meses vizinhos se sobrepunham. As duplicatas foram removidas pela chave data + hora + documento + valor + saldo.
- **Nubank:** os totais de entradas e saídas batem centavo por centavo com o cabeçalho do extrato.
- **Faturas de cartão:** cada pagamento de fatura foi **substituído pelas compras que ele pagou**, na data do pagamento (regime de caixa). A soma das compras bate com o valor pago em todas as faturas.

### 3.2 Classificação
Um conjunto de regras (de-para) atribui a cada lançamento:
- **Natureza:** Salão, Pessoal, Não operacional ou A confirmar
- **Grupo** e **subcategoria:** por exemplo, Salão › Equipe › Manicure, ou Pessoal › Mercado
- **Confiança** (alta, média ou baixa) e a **regra** aplicada, para dar rastreabilidade

O que as regras não resolviam virou uma **lista de pendências validada com a dona do negócio**, em cinco rodadas. Cada rodada mudou o retrato: a margem do salão começou em 82% e ficou em 68%, porque os custos do salão estavam escondidos em cartões e Pix sem identificação. Esse foi o maior aprendizado do projeto (ver seção 6).

**Contas compartilhadas** (luz e água da casa e do salão) e **repasses que juntavam duas coisas** (um Pix que pagava o financiamento e a obra) foram separados por **parâmetros editáveis** no Excel, sem nenhum valor fixo escondido em fórmula.

### 3.3 Excel em camadas
| Aba | Para que serve |
|---|---|
| `base_analitica` | Uma linha por lançamento, com a classificação (tabela `fLancamentos`) |
| `base_sintetica` | Agregado por mês × natureza × grupo, feito com SUMIFS |
| `resumo_salao` | Resultado simplificado e **conferência com os saldos dos extratos (diferença = 0 nos 3 meses)** |
| `pendencias` | Perguntas, respostas da dona e decisões tomadas |
| `regras_classificacao` | O de-para, reaproveitável nos próximos meses |
| `parametros` | Rateio de luz e água e valor do repasse do financiamento |
| `cartao_pessoal` | Compras do cartão pago por fora das contas analisadas |

### 3.4 Power BI
**Modelo estrela:** `fLancamentos` e `fCartaoPessoal` → `dCalendario`, com relacionamentos 1:N e filtro numa direção só. A data/hora automática foi desligada.

![Modelo](prints/03_modelo.png)

- **18 medidas DAX** ([ver todas](docs/medidas_dax.md)) em uma tabela própria, organizadas em pastas (resultado do salão, caixa, para onde vai o dinheiro, títulos dinâmicos). **Todas com descrição.**
- **Colunas calculadas** que traduzem a lógica do negócio: `Tipo de Gasto` (fixo, variável ou pontual) e `Etapa do Caixa` (a ordem da cascata).
- **Títulos dinâmicos** que mudam com o filtro e dão a conclusão do período. Exemplo: *"O salão lucrou R$ 29.278. O caixa só fechou negativo por causa do carro e da obra"*. Se o caixa ficar negativo **mesmo sem** gastos pontuais, o título passa a começar com "Atenção:".
- **Duas camadas de linguagem:** os rótulos dos visuais falam a língua da dona ("Lucro do salão", "De cada R$ 100, sobram"), e as medidas mantêm a nomenclatura técnica.
- **Privacidade:** a coluna com nomes de pessoas fica oculta, e nenhum visual identifica clientes ou familiares.

Todas as medidas foram **conferidas contra o resumo do Excel** antes de montar os visuais.

## 4. Resultados (01/09 a 20/11/2026)

![Para onde vai o dinheiro](prints/02_para_onde_vai.png)

| Indicador | Valor |
|---|---|
| Faturamento | R$ 43,2 mil |
| Lucro do salão | R$ 29,3 mil, **68% de margem** (R$ 68 de cada R$ 100) |
| Custo fixo (salão + casa) | ~R$ 3,7 mil por mês |
| Gasto do dia a dia da casa | R$ 22,4 mil, **R$ 77 de cada R$ 100 de lucro** |
| Gastos pontuais (carro e obra) | R$ 19,2 mil |
| Variação do caixa | **−R$ 6,8 mil**, mas **+R$ 12,4 mil sem carro e obra** |

**Conclusões**
1. **O salão é saudável:** margem de 68%, com custo fixo menor que metade do lucro mensal.
2. **A queda do caixa não vem do salão.** Vem de dois gastos pontuais (compra de carro e obra) pagos pelas mesmas contas.
3. **O ponto de atenção é o dia a dia:** em outubro, R$ 92 de cada R$ 100 de lucro foram para os gastos da casa. Os maiores itens são financiamento, mercado e ajuda à família.
4. **Recomendação:** separar as contas (Nubank PJ só para o salão) e definir um pró-labore mensal fixo. Sem isso, o lucro do negócio e o gasto da casa continuam indistinguíveis.

## 5. Estrutura do repositório

```
├── scripts/                      # pipeline em Python, na ordem de execução
│   ├── 01_caixa_ocr_parse.py        # OCR do extrato em imagem + leitura das linhas
│   ├── 02_caixa_validar_saldo.py    # remove duplicatas e valida cada linha pelo saldo
│   ├── 03_nubank_parse.py           # leitura do extrato PJ + conferência com o cabeçalho
│   ├── 04_unificar.py               # junta as contas num formato único
│   ├── 05_limpar_favorecidos.py     # padroniza históricos e nomes
│   ├── 06_faturas_cartao.py         # abre as faturas e confere com o valor pago
│   ├── 07_classificar.py            # regras de classificação (natureza, grupo, subcategoria)
│   └── 08_gerar_excel.py            # Excel em camadas com fórmulas e conferência
├── docs/
│   └── medidas_dax.md             # todas as medidas e colunas DAX, comentadas
├── prints/                       # imagens do dashboard e do modelo
└── README.md
```

> **Privacidade:** extratos, Excel e `.pbix` não estão no repositório, porque contêm dados financeiros reais. Nos scripts, os nomes de pessoas foram trocados por códigos (`TITULAR`, `FILHO_1`, `FORNECEDOR_01`…), sem mudar a lógica. No dashboard, a coluna de favorecidos fica oculta e nenhum visual identifica pessoas.

**Ferramentas:** Python (pandas, openpyxl, Tesseract OCR, pdftotext) · Excel · Power BI (Power Query, DAX, modelagem estrela)

## 6. O que aprendi

- **Resultado ≠ caixa.** O salão pode dar lucro e o caixa cair ao mesmo tempo. Explicar essa diferença com clareza foi mais importante que qualquer gráfico.
- **Validar antes de analisar.** Conferir o OCR pelo saldo e as faturas pelo valor pago deu confiança para afirmar os números sem "mais ou menos".
- **A conversa com o dono do negócio muda a análise.** As cinco rodadas de pendências reduziram o "a confirmar" a zero e mudaram a margem de 82% para 68%.
- **Escrever para quem decide.** "De cada R$ 100, sobram R$ 68" comunica mais que "margem líquida de 67,7%".

## 7. Próximos passos

- Atualizar mês a mês reaproveitando as regras de classificação
- Uma meta de pró-labore no dashboard e o acompanhamento do custo fixo
- Projeção de caixa com as parcelas futuras dos cartões
