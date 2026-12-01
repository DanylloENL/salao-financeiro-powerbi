# Medidas e colunas DAX

Exportadas do modelo `Salão · Power BI`. Todas as medidas ficam na tabela `_Medidas`, organizadas em pastas.

**Convenção de sinal:** em `fLancamentos[valor]`, entrada é positiva e saída é negativa. As medidas de custo começam com `-` para mostrar o valor em positivo.

---

## 1. Resultado do salão

### Receita
Entradas classificadas como Salão › Receita (Pix de clientes, depósitos em dinheiro).
```dax
Receita =
CALCULATE (
    SUM ( fLancamentos[valor] ),
    fLancamentos[natureza] = "Salão",
    fLancamentos[grupo] = "Receita"
)
```

### Custos do Salão
Saídas do salão pagas pelas contas analisadas: equipe, fornecedores, insumos, revenda, ocupação e DAS.
```dax
Custos do Salão =
- CALCULATE (
    SUM ( fLancamentos[valor] ),
    fLancamentos[natureza] = "Salão",
    fLancamentos[grupo] <> "Receita"
)
```

### Resultado Operacional
```dax
Resultado Operacional = [Receita] - [Custos do Salão]
```

### Margem Operacional
```dax
Margem Operacional = DIVIDE ( [Resultado Operacional], [Receita] )
```

### Salão no Cartão Pessoal
Compras do salão feitas no cartão pessoal, pago por uma conta fora da base. Entra só no resultado ajustado.
```dax
Salão no Cartão Pessoal =
- CALCULATE ( SUM ( fCartaoPessoal[valor] ), fCartaoPessoal[natureza] = "Salão" )
```

### Resultado Ajustado · rótulo no dashboard: "Lucro do salão"
```dax
Resultado Ajustado = [Resultado Operacional] - [Salão no Cartão Pessoal]
```

### Margem Ajustada
```dax
Margem Ajustada = DIVIDE ( [Resultado Ajustado], [Receita] )
```

### Sobra a cada R$ 100 · rótulo: "De cada R$ 100, sobram"
É a margem traduzida em reais, para quem não pensa em porcentagem.
```dax
Sobra a cada R$ 100 = [Margem Ajustada] * 100
```

---

## 2. Caixa

### Variação de Caixa
Bate com o saldo final menos o saldo inicial dos extratos.
```dax
Variação de Caixa = SUM ( fLancamentos[valor] )
```

### Não Recorrentes · rótulo: "Carro e obra (pontual)"
```dax
Não Recorrentes =
- CALCULATE ( SUM ( fLancamentos[valor] ), fLancamentos[grupo] = "Não recorrente" )
```

### Sobra sem Não Recorrentes · rótulo: "Sobra no caixa num mês normal"
```dax
Sobra sem Não Recorrentes = [Variação de Caixa] + [Não Recorrentes]
```

### Saídas
```dax
Saídas = - CALCULATE ( SUM ( fLancamentos[valor] ), fLancamentos[valor] < 0 )
```

---

## 3. Para onde vai o dinheiro

### Gasto do Dia a Dia
Gastos pessoais recorrentes, já descontados os reembolsos recebidos. Bate com a barra da cascata.
```dax
Gasto do Dia a Dia =
- CALCULATE ( [Variação de Caixa], fLancamentos[Etapa do Caixa] = "Gasto do dia a dia" )
```

### Custos Fixos
```dax
Custos Fixos = CALCULATE ( [Saídas], fLancamentos[Tipo de Gasto] = "Fixo" )
```

### Custo Fixo Médio Mensal · rótulo: "Custo fixo por mês"
```dax
Custo Fixo Médio Mensal = AVERAGEX ( VALUES ( dCalendario[AnoMês] ), [Custos Fixos] )
```

### Dia a Dia a cada R$ 100 de Lucro · rótulo: "De cada R$ 100 de lucro, vão para a casa"
```dax
Dia a Dia a cada R$ 100 de Lucro =
DIVIDE ( [Gasto do Dia a Dia], [Resultado Ajustado] ) * 100
```

---

## 9. Títulos dinâmicos

### Título Cascata
Dá a conclusão do período filtrado e tem três saídas possíveis: caixa positivo; caixa negativo só por causa de gastos pontuais; ou alerta, quando o caixa fica negativo mesmo sem eles.
```dax
Título Cascata =
VAR _lucro   = [Resultado Ajustado]
VAR _caixa   = [Variação de Caixa]
VAR _pontual = [Não Recorrentes]
VAR _sobra   = [Sobra sem Não Recorrentes]
VAR _fmt     = "R$ #,##0"
RETURN
    SWITCH (
        TRUE (),
        _caixa >= 0,
            "O salão lucrou " & FORMAT ( _lucro, _fmt )
                & " e o caixa fechou positivo em " & FORMAT ( _caixa, _fmt ),
        _sobra >= 0,
            "O salão lucrou " & FORMAT ( _lucro, _fmt )
                & ". O caixa só fechou negativo (" & FORMAT ( _caixa, _fmt )
                & ") por causa do carro e da obra (" & FORMAT ( _pontual, _fmt ) & ")",
        "Atenção: mesmo sem carro e obra, o caixa fechou negativo ("
            & FORMAT ( _caixa, _fmt ) & "). O salão lucrou " & FORMAT ( _lucro, _fmt )
    )
```

### Título Página 2
Encontra sozinho a maior categoria do período com `TOPN`.
```dax
Título Página 2 =
VAR _dia = [Gasto do Dia a Dia]
VAR _cada100 = [Dia a Dia a cada R$ 100 de Lucro]
VAR _top =
    TOPN (
        1,
        CALCULATETABLE ( VALUES ( fLancamentos[grupo] ), fLancamentos[Etapa do Caixa] = "Gasto do dia a dia" ),
        CALCULATE ( [Gasto do Dia a Dia] ), DESC
    )
VAR _topNome  = MAXX ( _top, fLancamentos[grupo] )
VAR _topValor = CALCULATE ( [Gasto do Dia a Dia], fLancamentos[grupo] = _topNome )
RETURN
    "O dia a dia levou " & FORMAT ( _dia, "R$ #,##0" )
        & " (R$ " & FORMAT ( _cada100, "0" ) & " de cada R$ 100 de lucro). O maior item foi "
        & _topNome & ": " & FORMAT ( _topValor, "R$ #,##0" )
```

---

## Colunas calculadas (fLancamentos)

### Tipo de Gasto
```dax
Tipo de Gasto =
SWITCH (
    TRUE (),
    fLancamentos[valor] >= 0, "Entrada",
    fLancamentos[grupo] = "Não recorrente", "Pontual",
    fLancamentos[grupo] IN { "Financiamentos", "Contas da casa", "Ocupação", "Impostos", "Equipe" }, "Fixo",
    fLancamentos[subcategoria] = "Academia", "Fixo",
    "Variável"
)
```

### Etapa do Caixa
É a categoria da cascata. Ela é ordenada por `Etapa do Caixa Ordem`, uma coluna oculta com a mesma lógica que devolve de 1 a 6.
```dax
Etapa do Caixa =
SWITCH (
    TRUE (),
    fLancamentos[natureza] = "Salão" && fLancamentos[grupo] = "Receita", "Faturamento",
    fLancamentos[natureza] = "Salão", "Custos do salão",
    fLancamentos[natureza] = "Não operacional", "Entradas extras",
    fLancamentos[natureza] = "Pessoal" && fLancamentos[grupo] = "Não recorrente", "Carro e obra",
    fLancamentos[natureza] = "Pessoal", "Gasto do dia a dia",
    "A confirmar"
)
```

## Calendário

```dax
dCalendario =
VAR _ini = DATE ( YEAR ( MIN ( fLancamentos[data] ) ), MONTH ( MIN ( fLancamentos[data] ) ), 1 )
VAR _fim = EOMONTH ( MAX ( fLancamentos[data] ), 0 )
RETURN
ADDCOLUMNS (
    CALENDAR ( _ini, _fim ),
    "Ano", YEAR ( [Date] ),
    "Mês nº", MONTH ( [Date] ),
    "Mês", FORMAT ( [Date], "mmm/yy" ),
    "AnoMês", FORMAT ( [Date], "yyyy-mm" ),
    "Dia da semana", FORMAT ( [Date], "ddd" ),
    "Dia da semana nº", WEEKDAY ( [Date], 2 )
)
```
