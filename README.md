# Analise de Dados de Estoque e Controle de Perda em uma Padaria

Neste projeto, eu simulei uma rotina de analise de dados dentro de um ERP de padaria, com foco em estoque, validade, risco de ruptura e custo de perda. A ideia foi montar um case que ficasse com cara de portfolio real: simples de entender, bem organizado e com entrega visualmente clara.

O recorte esta concentrado em **Guaratingueta**, com leitura por unidade, bairro, setor, item e categoria.

## Objetivo

Aqui, eu quis transformar um CSV bruto de movimentacao de estoque em informacao util para a operacao da padaria. O foco do projeto e mostrar:

- leitura e tratamento de dado com `pandas`
- padronizacao de registro bruto
- criacao de indicador operacional
- analise de perda e estoque critico
- visualizacao com `matplotlib`
- organizacao de projeto para GitHub e portfolio

## Contexto do case

O ERP da padaria registra entrada, consumo de producao, venda, perda, ajuste e transferencia. A partir disso, eu busquei responder perguntas como:

- qual item pesa mais no custo de perda
- qual setor concentra mais desperdicio
- qual unidade merece mais atencao
- qual item aparece mais vezes perto do vencimento
- onde o estoque cai com mais frequencia para um nivel critico

Quando o CSV nao existe, o proprio projeto gera uma base ficticia coerente com esse cenario.

## Tecnologia usada

- Python 3
- pandas
- matplotlib
- numpy
- Jupyter Notebook
- CSV como entrada e saida

## Estrutura do projeto

```text
Python_Pandas/
|-- dados/
|   `-- estoque_padaria.csv
|-- notebooks/
|   `-- analise_estoque_padaria.ipynb
|-- outputs/
|   |-- base_enriquecida.csv
|   |-- conclusao_negocio.md
|   |-- resumo_geral.csv
|   |-- movimentacao_por_tipo.csv
|   |-- consumo_por_item.csv
|   |-- perda_por_item.csv
|   |-- perda_por_categoria.csv
|   |-- perda_por_setor.csv
|   |-- perda_por_bairro.csv
|   |-- perda_por_motivo.csv
|   |-- estoque_critico_por_item.csv
|   |-- custo_perda_por_unidade.csv
|   |-- grafico_perda_item.png
|   |-- grafico_perda_categoria.png
|   |-- grafico_estoque_critico.png
|   |-- grafico_movimentacao_tipo.png
|   |-- grafico_custo_perda_unidade.png
|   `-- grafico_movimentacao_mes.png
|-- src/
|   `-- analise.py
|-- .gitignore
|-- README.md
`-- requirements.txt
```

## Etapa da analise

### 1. Carregamento e diagnostico inicial

- leitura do CSV
- visualizacao das primeiras linhas
- inspecao de tipo de dado
- contagem de valor ausente
- identificacao de registro duplicado

### 2. Limpeza e padronizacao

- normalizacao de coluna
- remocao de espaco extra
- consolidacao de categoria
- correcao de cidade, unidade, bairro, setor, item e fornecedor
- conversao correta de data
- recalculo de `valor_movimentacao` quando necessario
- remocao de duplicado

### 3. Enriquecimento analitico

Ao longo da analise, eu criei coluna de apoio como:

- `mes_movimentacao`
- `nome_mes`
- `dia_semana`
- `hora_movimentacao`
- `tipo_fluxo`
- `perda_registrada`
- `consumo_registrado`
- `item_critico`
- `faixa_validade`
- `custo_perda`
- `percentual_perda_item`

### 4. Analise exploratoria

O projeto gera leitura como:

- total de movimentacao
- entrada, saida e perda
- custo total de perda
- consumo por item
- perda por item, categoria, setor, bairro e motivo
- custo de perda por unidade
- item com mais ocorrencia de estoque critico
- dia e horario com maior movimentacao
- item com maior risco de validade

## Resultado da execucao atual

Com a base atual gerada pelo projeto:

- `260` movimentacoes foram tratadas e analisadas
- `34` registros de perda foram identificados
- o custo total de perda ficou em `R$ 3.400,59`
- `Bolo de chocolate` liderou o custo de perda, com `R$ 994,25`
- `Confeitaria` concentrou o maior custo de perda, com `R$ 1.628,08`
- `Unidade Vila Paraiba` foi a unidade mais impactada, com `R$ 1.427,32`
- `Bolo de chocolate` apareceu `13` vezes em estoque critico
- `Salgado assado` foi o item mais recorrente entre registros com validade curta, com `22` ocorrencias

## Leitura de negocio

O que eu destacaria a partir desse resultado:

- vale revisar o giro e a producao de item pronto da confeitaria, principalmente `Bolo de chocolate`
- a `Unidade Vila Paraiba` merece acompanhamento mais proximo porque concentra o maior impacto financeiro
- o controle de validade ainda tem espaco para melhorar, especialmente em item com vencimento curto
- item com recorrencia de estoque critico pede ajuste de reposicao e compra
- a rotina de perda por setor pode ajudar a reduzir sobra e desperdicio no dia a dia

## Visualizacao

### Custo de perda por item

![Custo de perda por item](outputs/grafico_perda_item.png)

### Custo de perda por categoria

![Custo de perda por categoria](outputs/grafico_perda_categoria.png)

### Ocorrencia de estoque critico por item

![Ocorrencia de estoque critico por item](outputs/grafico_estoque_critico.png)

### Movimentacao por tipo

![Movimentacao por tipo](outputs/grafico_movimentacao_tipo.png)

### Custo de perda por unidade

![Custo de perda por unidade](outputs/grafico_custo_perda_unidade.png)

### Evolucao mensal da movimentacao

![Evolucao mensal da movimentacao](outputs/grafico_movimentacao_mes.png)

## Como executar localmente

1. Instale a dependencia:

```bash
pip install -r requirements.txt
```

2. Rode o script principal:

```bash
python src/analise.py
```

3. Abra o notebook:

```bash
jupyter notebook notebooks/analise_estoque_padaria.ipynb
```

## Entrega gerada

Quando eu executo o script, a pasta `outputs/` passa a ter:

- resumo analitico em CSV
- base enriquecida para inspecao
- grafico pronto para apresentacao
- conclusao de negocio em Markdown

## O que esse projeto mostra

Neste projeto, eu procurei deixar claro que consigo:

- organizar um projeto de analise de dados de ponta a ponta
- tratar base bruta com `pandas`
- transformar registro operacional em insight
- apresentar resultado de forma visual e legivel
- montar uma entrega com cara de portfolio, e nao so de exercicio

## Ideia de evolucao

- incluir curva ABC de insumo
- adicionar cobertura de estoque em dia
- comparar perda por turno ou responsavel
- separar materia-prima de produto pronto em visoes diferentes
- criar uma versao interativa em Streamlit ou Power BI
