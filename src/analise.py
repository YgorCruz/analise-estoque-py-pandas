"""Modulo principal do projeto.

Neste arquivo, eu concentro o fluxo principal da analise de estoque e
controle de perda de uma padaria. Ele cuida de:
- gerar uma base ficticia de movimentacao de estoque
- limpar e padronizar o registro bruto
- enriquecer a base com indicador operacional
- consolidar tabela analitica
- exportar CSV, grafico e conclusao para a pasta de outputs
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd


DIRETORIO_BASE = Path(__file__).resolve().parents[1]
DIRETORIO_DADOS = DIRETORIO_BASE / "dados"
DIRETORIO_OUTPUTS = DIRETORIO_BASE / "outputs"
CAMINHO_DADOS = DIRETORIO_DADOS / "estoque_padaria.csv"
DIRETORIO_CONFIG_MPL = DIRETORIO_BASE / ".matplotlib"

os.environ.setdefault("MPLCONFIGDIR", str(DIRETORIO_CONFIG_MPL))

import matplotlib.pyplot as plt


ROTULOS_MESES = {
    1: "Jan",
    2: "Fev",
    3: "Mar",
    4: "Abr",
    5: "Mai",
    6: "Jun",
    7: "Jul",
    8: "Ago",
    9: "Set",
    10: "Out",
    11: "Nov",
    12: "Dez",
}

ROTULOS_DIAS_SEMANA = {
    "Monday": "Segunda",
    "Tuesday": "Terca",
    "Wednesday": "Quarta",
    "Thursday": "Quinta",
    "Friday": "Sexta",
    "Saturday": "Sabado",
    "Sunday": "Domingo",
}

UNIDADES_PADARIA = [
    {"unidade": "Matriz Centro", "bairro": "Centro"},
    {"unidade": "Loja Beira Rio", "bairro": "Beira Rio"},
    {"unidade": "Unidade Vila Paraiba", "bairro": "Vila Paraiba"},
    {"unidade": "Unidade Pedregulho", "bairro": "Pedregulho"},
]

FORNECEDORES = [
    "Moinho Mantiqueira",
    "Laticinios Serra Azul",
    "Distribuidora Vale Sul",
    "Frios Aparecida",
    "Atacado Pao Nosso",
    "Cafe da Serra",
    "Embalagens Guara Pack",
]

RESPONSAVEIS = [
    "Aline Santos",
    "Bruno Pires",
    "Carla Mendes",
    "Diego Almeida",
    "Fernanda Rocha",
    "Marcos Lima",
]

TIPOS_MOVIMENTACAO = [
    "Entrada",
    "Consumo Producao",
    "Venda",
    "Perda",
    "Ajuste",
    "Transferencia",
]

MOTIVOS_PERDA = [
    "Validade vencida",
    "Erro de producao",
    "Quebra no manuseio",
    "Armazenamento inadequado",
    "Sobra sem aproveitamento",
    "Dano no transporte",
]

CATALOGO_ITENS = {
    "Farinha de trigo": {
        "categoria_item": "Insumos secos",
        "unidade_medida": "kg",
        "custo_base": 4.8,
        "estoque_minimo": 35,
        "validade_base": 90,
        "setores": ["Estoque", "Producao"],
        "peso": 1.2,
    },
    "Acucar refinado": {
        "categoria_item": "Insumos secos",
        "unidade_medida": "kg",
        "custo_base": 4.4,
        "estoque_minimo": 22,
        "validade_base": 120,
        "setores": ["Estoque", "Confeitaria"],
        "peso": 1.0,
    },
    "Fermento biologico": {
        "categoria_item": "Insumos secos",
        "unidade_medida": "kg",
        "custo_base": 19.0,
        "estoque_minimo": 8,
        "validade_base": 45,
        "setores": ["Estoque", "Producao"],
        "peso": 0.7,
    },
    "Chocolate em po": {
        "categoria_item": "Confeitaria",
        "unidade_medida": "kg",
        "custo_base": 18.5,
        "estoque_minimo": 10,
        "validade_base": 120,
        "setores": ["Estoque", "Confeitaria"],
        "peso": 0.9,
    },
    "Ovos": {
        "categoria_item": "Pereciveis",
        "unidade_medida": "un",
        "custo_base": 0.85,
        "estoque_minimo": 180,
        "validade_base": 15,
        "setores": ["Estoque", "Producao", "Confeitaria"],
        "peso": 1.1,
    },
    "Leite integral": {
        "categoria_item": "Laticinios",
        "unidade_medida": "l",
        "custo_base": 4.2,
        "estoque_minimo": 26,
        "validade_base": 10,
        "setores": ["Estoque", "Confeitaria", "Lanchonete"],
        "peso": 1.0,
    },
    "Manteiga sem sal": {
        "categoria_item": "Laticinios",
        "unidade_medida": "kg",
        "custo_base": 34.0,
        "estoque_minimo": 6,
        "validade_base": 20,
        "setores": ["Estoque", "Confeitaria"],
        "peso": 0.8,
    },
    "Queijo mussarela": {
        "categoria_item": "Frios",
        "unidade_medida": "kg",
        "custo_base": 32.0,
        "estoque_minimo": 8,
        "validade_base": 12,
        "setores": ["Estoque", "Lanchonete"],
        "peso": 0.9,
    },
    "Presunto cozido": {
        "categoria_item": "Frios",
        "unidade_medida": "kg",
        "custo_base": 29.5,
        "estoque_minimo": 7,
        "validade_base": 10,
        "setores": ["Estoque", "Lanchonete"],
        "peso": 0.8,
    },
    "Cafe em grao": {
        "categoria_item": "Bebidas",
        "unidade_medida": "kg",
        "custo_base": 24.0,
        "estoque_minimo": 5,
        "validade_base": 60,
        "setores": ["Estoque", "Lanchonete"],
        "peso": 0.6,
    },
    "Caixa para bolo": {
        "categoria_item": "Embalagens",
        "unidade_medida": "un",
        "custo_base": 1.2,
        "estoque_minimo": 70,
        "validade_base": 240,
        "setores": ["Estoque", "Loja"],
        "peso": 0.5,
    },
    "Embalagem para salgado": {
        "categoria_item": "Embalagens",
        "unidade_medida": "un",
        "custo_base": 0.45,
        "estoque_minimo": 120,
        "validade_base": 240,
        "setores": ["Estoque", "Loja"],
        "peso": 0.6,
    },
    "Pao frances": {
        "categoria_item": "Produtos prontos",
        "unidade_medida": "un",
        "custo_base": 0.5,
        "estoque_minimo": 150,
        "validade_base": 1,
        "setores": ["Padaria", "Loja"],
        "peso": 1.4,
    },
    "Bolo de chocolate": {
        "categoria_item": "Produtos prontos",
        "unidade_medida": "un",
        "custo_base": 18.0,
        "estoque_minimo": 8,
        "validade_base": 3,
        "setores": ["Confeitaria", "Loja"],
        "peso": 0.8,
    },
    "Sonho recheado": {
        "categoria_item": "Produtos prontos",
        "unidade_medida": "un",
        "custo_base": 3.1,
        "estoque_minimo": 24,
        "validade_base": 2,
        "setores": ["Confeitaria", "Loja"],
        "peso": 0.8,
    },
    "Salgado assado": {
        "categoria_item": "Produtos prontos",
        "unidade_medida": "un",
        "custo_base": 2.7,
        "estoque_minimo": 30,
        "validade_base": 2,
        "setores": ["Lanchonete", "Loja"],
        "peso": 1.0,
    },
    "Cafe coado": {
        "categoria_item": "Bebidas",
        "unidade_medida": "un",
        "custo_base": 1.4,
        "estoque_minimo": 18,
        "validade_base": 1,
        "setores": ["Lanchonete", "Loja"],
        "peso": 0.7,
    },
}


def garantir_diretorios() -> None:
    """Cria os diretorios necessarios usados pelo projeto.

    Parametros:
        Nenhum.

    Retorno:
        None.

    Efeitos colaterais:
        Cria as pastas de dados, outputs e cache local do Matplotlib quando
        elas ainda nao existem.
    """

    DIRETORIO_DADOS.mkdir(parents=True, exist_ok=True)
    DIRETORIO_OUTPUTS.mkdir(parents=True, exist_ok=True)
    DIRETORIO_CONFIG_MPL.mkdir(parents=True, exist_ok=True)


def sortear_com_pesos(
    gerador_aleatorio: np.random.Generator, valores: list[str], pesos: list[float]
) -> str:
    """Sorteia um valor de forma ponderada.

    Parametros:
        gerador_aleatorio: gerador numerico usado para reproducao do dataset.
        valores: lista de valores possiveis.
        pesos: pesos relativos aplicados a cada valor.

    Retorno:
        Uma string sorteada a partir da distribuicao informada.

    Efeitos colaterais:
        Nenhum.
    """

    return str(gerador_aleatorio.choice(valores, p=np.array(pesos) / np.sum(pesos)))


def selecionar_item_para_movimentacao(
    gerador_aleatorio: np.random.Generator, tipo_movimentacao: str
) -> tuple[str, dict[str, Any]]:
    """Seleciona um item coerente com o tipo de movimentacao.

    Parametros:
        gerador_aleatorio: gerador numerico usado na simulacao.
        tipo_movimentacao: natureza da movimentacao de estoque.

    Retorno:
        Tupla com nome do item e seus metadados.

    Efeitos colaterais:
        Nenhum.
    """

    categorias_venda = {"Produtos prontos", "Bebidas"}
    categorias_consumo = {
        "Insumos secos",
        "Confeitaria",
        "Pereciveis",
        "Laticinios",
        "Frios",
        "Embalagens",
    }

    itens_filtrados: list[tuple[str, dict[str, Any]]] = []
    for item, metadados_item in CATALOGO_ITENS.items():
        categoria_item = metadados_item["categoria_item"]
        if tipo_movimentacao == "Venda" and categoria_item not in categorias_venda:
            continue
        if tipo_movimentacao == "Consumo Producao" and categoria_item not in categorias_consumo:
            continue
        if tipo_movimentacao == "Transferencia" and categoria_item == "Produtos prontos":
            continue
        itens_filtrados.append((item, metadados_item))

    if not itens_filtrados:
        itens_filtrados = list(CATALOGO_ITENS.items())

    itens = [item for item, _ in itens_filtrados]
    pesos = [float(metadados_item["peso"]) for _, metadados_item in itens_filtrados]
    item_sorteado = sortear_com_pesos(gerador_aleatorio, itens, pesos)
    return item_sorteado, CATALOGO_ITENS[item_sorteado]


def gerar_quantidade_movimentacao(
    gerador_aleatorio: np.random.Generator,
    metadados_item: dict[str, Any],
    tipo_movimentacao: str,
) -> float:
    """Gera uma quantidade coerente com o item e o tipo de movimentacao.

    Parametros:
        gerador_aleatorio: gerador numerico usado na simulacao.
        metadados_item: dicionario com os atributos do item selecionado.
        tipo_movimentacao: natureza da movimentacao de estoque.

    Retorno:
        Quantidade movimentada em formato numerico.

    Efeitos colaterais:
        Nenhum.
    """

    unidade_medida = str(metadados_item["unidade_medida"])
    categoria_item = str(metadados_item["categoria_item"])

    limites_por_tipo = {
        "Entrada": {"kg": (8, 45), "l": (10, 36), "un": (24, 260)},
        "Consumo Producao": {"kg": (2, 14), "l": (3, 16), "un": (18, 180)},
        "Venda": {"kg": (1, 6), "l": (1, 5), "un": (8, 120)},
        "Perda": {"kg": (1, 8), "l": (1, 6), "un": (4, 60)},
        "Ajuste": {"kg": (1, 5), "l": (1, 4), "un": (4, 40)},
        "Transferencia": {"kg": (2, 10), "l": (2, 8), "un": (8, 70)},
    }

    minimo, maximo = limites_por_tipo[tipo_movimentacao][unidade_medida]
    quantidade = float(gerador_aleatorio.uniform(minimo, maximo))

    if categoria_item == "Produtos prontos" and unidade_medida == "un":
        quantidade = float(gerador_aleatorio.integers(int(minimo), int(maximo) + 1))
    elif unidade_medida == "un":
        quantidade = float(
            gerador_aleatorio.integers(max(1, int(minimo)), int(maximo) + 1)
        )
    else:
        quantidade = round(quantidade, 2)

    return max(quantidade, 1.0)


def definir_setor_movimentacao(
    gerador_aleatorio: np.random.Generator,
    tipo_movimentacao: str,
    metadados_item: dict[str, Any],
) -> str:
    """Define o setor mais plausivel para o registro.

    Parametros:
        gerador_aleatorio: gerador numerico usado na simulacao.
        tipo_movimentacao: natureza da movimentacao de estoque.
        metadados_item: dicionario com os atributos do item selecionado.

    Retorno:
        Nome do setor associado ao registro.

    Efeitos colaterais:
        Nenhum.
    """

    if tipo_movimentacao == "Entrada":
        return "Estoque"
    if tipo_movimentacao == "Transferencia":
        return "Logistica"
    if tipo_movimentacao == "Ajuste":
        return sortear_com_pesos(
            gerador_aleatorio,
            ["Estoque", "Producao", "Confeitaria"],
            [0.5, 0.25, 0.25],
        )

    setores_item = list(metadados_item["setores"])
    pesos = [1.0] * len(setores_item)
    return sortear_com_pesos(gerador_aleatorio, setores_item, pesos)


def classificar_status_item(
    saldo_apos_movimentacao: float, estoque_minimo: float, dias_para_validade: int
) -> str:
    """Classifica o status operacional do item apos a movimentacao.

    Parametros:
        saldo_apos_movimentacao: saldo estimado apos o registro.
        estoque_minimo: patamar minimo definido para o item.
        dias_para_validade: dias restantes para o vencimento.

    Retorno:
        Texto padronizado com o status do item.

    Efeitos colaterais:
        Nenhum.
    """

    if dias_para_validade <= 0:
        return "Vencido"
    if saldo_apos_movimentacao <= estoque_minimo:
        return "Abaixo do minimo"
    if dias_para_validade <= 3:
        return "Proximo do vencimento"
    return "Regular"


def aplicar_ruidos_controlados(
    dados: pd.DataFrame, gerador_aleatorio: np.random.Generator
) -> pd.DataFrame:
    """Aplica inconsistencias leves para simular um extrato bruto de ERP.

    Parametros:
        dados: base sintetica ja coerente, mas ainda sem ruidos.
        gerador_aleatorio: gerador numerico usado para reproducao do dataset.

    Retorno:
        DataFrame com pequenas inconsistencias intencionais.

    Efeitos colaterais:
        Nenhum.
    """

    dados_com_ruido = dados.copy()

    # Espacos extras, caixa inconsistente e pequenas variacoes de grafia ajudam
    # a deixar a etapa de limpeza mais proxima de uma rotina real de ERP.
    colunas_texto = [
        "cidade",
        "bairro",
        "setor",
        "item",
        "tipo_movimentacao",
        "fornecedor",
        "responsavel",
        "origem_registro",
    ]
    for coluna in colunas_texto:
        indices_ruido = gerador_aleatorio.choice(
            dados_com_ruido.index,
            size=max(4, len(dados_com_ruido) // 18),
            replace=False,
        )
        for indice in indices_ruido:
            valor_atual = str(dados_com_ruido.at[indice, coluna])
            modo = int(gerador_aleatorio.integers(0, 3))
            if modo == 0:
                dados_com_ruido.at[indice, coluna] = f" {valor_atual.lower()} "
            elif modo == 1:
                dados_com_ruido.at[indice, coluna] = valor_atual.upper()
            else:
                dados_com_ruido.at[indice, coluna] = valor_atual.replace(" ", "  ")

    if not dados_com_ruido.empty:
        dados_com_ruido.loc[dados_com_ruido.index[:6], "cidade"] = [
            "guaratingueta ",
            "GUARATINGUETA",
            " Guaratingueta",
            "guaratingueta",
            "GUARATINGUETA ",
            "guaratingueta",
        ]

    indices_valor_inconsistente = gerador_aleatorio.choice(
        dados_com_ruido.index,
        size=max(6, len(dados_com_ruido) // 20),
        replace=False,
    )
    for indice in indices_valor_inconsistente:
        fator = float(gerador_aleatorio.uniform(0.88, 1.15))
        dados_com_ruido.at[indice, "valor_movimentacao"] = round(
            float(dados_com_ruido.at[indice, "valor_movimentacao"]) * fator, 2
        )

    indices_perda_sem_motivo = dados_com_ruido.loc[
        dados_com_ruido["tipo_movimentacao"] == "Perda"
    ].index
    if len(indices_perda_sem_motivo) > 0:
        quantidade_nulos = min(
            max(3, len(indices_perda_sem_motivo) // 6),
            len(indices_perda_sem_motivo),
        )
        indices_nulos = gerador_aleatorio.choice(
            indices_perda_sem_motivo, size=quantidade_nulos, replace=False
        )
        dados_com_ruido.loc[indices_nulos, "motivo_perda"] = np.nan

    indices_fornecedor_nulo = gerador_aleatorio.choice(
        dados_com_ruido.index,
        size=max(5, len(dados_com_ruido) // 22),
        replace=False,
    )
    dados_com_ruido.loc[indices_fornecedor_nulo, "fornecedor"] = np.nan

    duplicados_controlados = dados_com_ruido.sample(
        n=min(8, len(dados_com_ruido)),
        replace=False,
        random_state=42,
    )
    dados_com_ruido = pd.concat(
        [dados_com_ruido, duplicados_controlados], ignore_index=True
    )
    return dados_com_ruido


def gerar_base_ficticia(
    caminho: Path, quantidade_registros: int = 260, semente: int = 42
) -> pd.DataFrame:
    """Gera uma base ficticia de movimentacoes de estoque da padaria.

    Parametros:
        caminho: local onde o CSV bruto sera salvo.
        quantidade_registros: quantidade de linhas validas desejadas antes da
            inclusao proposital de duplicados.
        semente: semente para reproducao dos dados sinteticos.

    Retorno:
        DataFrame com os dados brutos gerados.

    Efeitos colaterais:
        Salva o arquivo CSV bruto no caminho informado.
    """

    gerador_aleatorio = np.random.default_rng(semente)
    pesos_tipos = [0.23, 0.27, 0.2, 0.12, 0.1, 0.08]
    saldos_por_item_unidade: dict[tuple[str, str], float] = {}
    linhas: list[dict[str, Any]] = []
    data_inicial = pd.Timestamp("2026-01-02 05:30:00")

    for indice in range(quantidade_registros):
        tipo_movimentacao = sortear_com_pesos(
            gerador_aleatorio, TIPOS_MOVIMENTACAO, pesos_tipos
        )
        item, metadados_item = selecionar_item_para_movimentacao(
            gerador_aleatorio, tipo_movimentacao
        )
        unidade_escolhida = UNIDADES_PADARIA[
            int(gerador_aleatorio.integers(0, len(UNIDADES_PADARIA)))
        ]
        unidade = unidade_escolhida["unidade"]
        bairro = unidade_escolhida["bairro"]

        data_movimentacao = data_inicial + pd.Timedelta(
            days=int(gerador_aleatorio.integers(0, 150)),
            hours=int(gerador_aleatorio.integers(0, 16)),
            minutes=int(gerador_aleatorio.integers(0, 60)),
        )

        quantidade = gerar_quantidade_movimentacao(
            gerador_aleatorio, metadados_item, tipo_movimentacao
        )
        custo_unitario = round(
            float(metadados_item["custo_base"])
            * float(gerador_aleatorio.uniform(0.94, 1.09)),
            2,
        )
        valor_movimentacao = round(quantidade * custo_unitario, 2)

        dias_para_validade_base = int(metadados_item["validade_base"])
        if tipo_movimentacao == "Perda":
            dias_para_validade = int(
                gerador_aleatorio.integers(-1, max(2, min(dias_para_validade_base, 6)))
            )
        else:
            dias_para_validade = int(
                gerador_aleatorio.integers(
                    max(0, dias_para_validade_base // 4),
                    dias_para_validade_base + 1,
                )
            )

        estoque_minimo = int(metadados_item["estoque_minimo"])
        chave_saldo = (unidade, item)
        saldo_inicial = saldos_por_item_unidade.setdefault(
            chave_saldo,
            float(
                gerador_aleatorio.uniform(
                    estoque_minimo * 2.2, estoque_minimo * 5.2
                )
            ),
        )

        if tipo_movimentacao == "Entrada":
            saldo_apos_movimentacao = saldo_inicial + quantidade
        else:
            quantidade = min(quantidade, saldo_inicial + max(3.0, estoque_minimo * 0.35))
            saldo_apos_movimentacao = max(0.0, saldo_inicial - quantidade)

        saldos_por_item_unidade[chave_saldo] = float(saldo_apos_movimentacao)
        status_item = classificar_status_item(
            saldo_apos_movimentacao,
            estoque_minimo,
            dias_para_validade,
        )

        linhas.append(
            {
                "id_movimentacao": 10000 + indice,
                "data_movimentacao": data_movimentacao.strftime("%d/%m/%Y %H:%M"),
                "unidade": unidade,
                "cidade": "Guaratingueta",
                "bairro": bairro,
                "setor": definir_setor_movimentacao(
                    gerador_aleatorio, tipo_movimentacao, metadados_item
                ),
                "categoria_item": metadados_item["categoria_item"],
                "item": item,
                "tipo_movimentacao": tipo_movimentacao,
                "quantidade": round(quantidade, 2),
                "unidade_medida": metadados_item["unidade_medida"],
                "custo_unitario": custo_unitario,
                "valor_movimentacao": valor_movimentacao,
                "fornecedor": sortear_com_pesos(
                    gerador_aleatorio,
                    FORNECEDORES,
                    [0.18, 0.14, 0.18, 0.12, 0.14, 0.1, 0.14],
                ),
                "motivo_perda": (
                    sortear_com_pesos(
                        gerador_aleatorio,
                        MOTIVOS_PERDA,
                        [0.28, 0.18, 0.12, 0.14, 0.18, 0.1],
                    )
                    if tipo_movimentacao == "Perda"
                    else np.nan
                ),
                "responsavel": sortear_com_pesos(
                    gerador_aleatorio,
                    RESPONSAVEIS,
                    [0.18, 0.16, 0.18, 0.16, 0.15, 0.17],
                ),
                "status_item": status_item,
                "dias_para_validade": dias_para_validade,
                "estoque_minimo": estoque_minimo,
                "saldo_apos_movimentacao": round(saldo_apos_movimentacao, 2),
                "origem_registro": sortear_com_pesos(
                    gerador_aleatorio,
                    ["ERP", "Coletor", "Lancamento Manual", "Planilha Importada"],
                    [0.46, 0.24, 0.22, 0.08],
                ),
            }
        )

    dados_brutos = pd.DataFrame(linhas).sort_values(
        by="data_movimentacao", ascending=True
    ).reset_index(drop=True)
    dados_brutos = aplicar_ruidos_controlados(dados_brutos, gerador_aleatorio)
    dados_brutos.to_csv(caminho, index=False, encoding="utf-8-sig")
    return dados_brutos


def normalizar_nomes_colunas(colunas: pd.Index) -> list[str]:
    """Padroniza os nomes das colunas para o formato snake_case.

    Parametros:
        colunas: indice com os nomes atuais das colunas.

    Retorno:
        Lista com os nomes padronizados.

    Efeitos colaterais:
        Nenhum.
    """

    return [
        str(coluna)
        .strip()
        .lower()
        .replace(" ", "_")
        .replace("-", "_")
        .replace("/", "_")
        for coluna in colunas
    ]


def normalizar_texto(valor: Any) -> Any:
    """Remove espacos extras e normaliza textos simples.

    Parametros:
        valor: valor original da celula.

    Retorno:
        Valor textual limpo ou o proprio valor quando nao for string.

    Efeitos colaterais:
        Nenhum.
    """

    if not isinstance(valor, str):
        return valor
    texto_limpo = " ".join(valor.split())
    return texto_limpo.strip()


def normalizar_chave_texto(valor: Any) -> str:
    """Converte um texto para uma chave de comparacao previsivel.

    Parametros:
        valor: valor original da celula.

    Retorno:
        String reduzida, em minusculo e sem separadores relevantes.

    Efeitos colaterais:
        Nenhum.
    """

    texto = str(normalizar_texto(valor)).lower()
    return (
        texto.replace("-", " ")
        .replace("_", " ")
        .replace("/", " ")
        .replace("  ", " ")
        .strip()
    )


def aplicar_formato_titulo_serie(serie: pd.Series) -> pd.Series:
    """Aplica capitalizacao padronizada a uma serie textual.

    Parametros:
        serie: coluna textual a ser ajustada.

    Retorno:
        Serie com o formato de titulo aplicado quando houver texto.

    Efeitos colaterais:
        Nenhum.
    """

    return serie.apply(lambda valor: valor.title() if isinstance(valor, str) else valor)


def limpar_colunas_categoricas(dados: pd.DataFrame) -> pd.DataFrame:
    """Padroniza categorias textuais do dataset bruto.

    Parametros:
        dados: base de dados apos a normalizacao inicial.

    Retorno:
        DataFrame com colunas categoricas consolidadas.

    Efeitos colaterais:
        Nenhum.
    """

    dados_limpos = dados.copy()
    colunas_textuais = [
        "unidade",
        "cidade",
        "bairro",
        "setor",
        "categoria_item",
        "item",
        "tipo_movimentacao",
        "unidade_medida",
        "fornecedor",
        "motivo_perda",
        "responsavel",
        "status_item",
        "origem_registro",
    ]

    for coluna in colunas_textuais:
        if coluna in dados_limpos.columns:
            dados_limpos[coluna] = dados_limpos[coluna].apply(normalizar_texto)

    dados_limpos["cidade"] = "Guaratingueta"

    mapeamento_unidade = {
        "matriz centro": "Matriz Centro",
        "loja beira rio": "Loja Beira Rio",
        "unidade vila paraiba": "Unidade Vila Paraiba",
        "unidade pedregulho": "Unidade Pedregulho",
    }
    dados_limpos["unidade"] = dados_limpos["unidade"].apply(
        lambda valor: mapeamento_unidade.get(
            normalizar_chave_texto(valor), "Matriz Centro"
        )
    )

    mapeamento_bairro = {
        "centro": "Centro",
        "beira rio": "Beira Rio",
        "vila paraiba": "Vila Paraiba",
        "pedregulho": "Pedregulho",
    }
    dados_limpos["bairro"] = dados_limpos["bairro"].apply(
        lambda valor: mapeamento_bairro.get(normalizar_chave_texto(valor), "Centro")
    )

    mapeamento_setor = {
        "estoque": "Estoque",
        "producao": "Producao",
        "confeitaria": "Confeitaria",
        "lanchonete": "Lanchonete",
        "loja": "Loja",
        "padaria": "Padaria",
        "logistica": "Logistica",
    }
    dados_limpos["setor"] = dados_limpos["setor"].apply(
        lambda valor: mapeamento_setor.get(normalizar_chave_texto(valor), "Estoque")
    )

    mapeamento_categoria = {
        normalizar_chave_texto(categoria): categoria
        for categoria in {meta["categoria_item"] for meta in CATALOGO_ITENS.values()}
    }
    dados_limpos["categoria_item"] = dados_limpos["categoria_item"].apply(
        lambda valor: mapeamento_categoria.get(
            normalizar_chave_texto(valor), "Insumos secos"
        )
    )

    mapeamento_item = {
        normalizar_chave_texto(item): item for item in CATALOGO_ITENS.keys()
    }
    dados_limpos["item"] = dados_limpos["item"].apply(
        lambda valor: mapeamento_item.get(
            normalizar_chave_texto(valor), "Farinha de trigo"
        )
    )

    mapeamento_tipo_movimentacao = {
        "entrada": "Entrada",
        "consumo producao": "Consumo Producao",
        "venda": "Venda",
        "perda": "Perda",
        "ajuste": "Ajuste",
        "transferencia": "Transferencia",
    }
    dados_limpos["tipo_movimentacao"] = dados_limpos["tipo_movimentacao"].apply(
        lambda valor: mapeamento_tipo_movimentacao.get(
            normalizar_chave_texto(valor), "Entrada"
        )
    )

    mapeamento_unidade_medida = {"kg": "kg", "l": "l", "un": "un"}
    dados_limpos["unidade_medida"] = dados_limpos["unidade_medida"].apply(
        lambda valor: mapeamento_unidade_medida.get(
            normalizar_chave_texto(valor), "un"
        )
    )

    mapeamento_status_item = {
        "regular": "Regular",
        "abaixo do minimo": "Abaixo do minimo",
        "proximo do vencimento": "Proximo do vencimento",
        "vencido": "Vencido",
    }
    dados_limpos["status_item"] = dados_limpos["status_item"].apply(
        lambda valor: mapeamento_status_item.get(
            normalizar_chave_texto(valor), "Regular"
        )
    )

    mapeamento_origem = {
        "erp": "ERP",
        "coletor": "Coletor",
        "lancamento manual": "Lancamento Manual",
        "planilha importada": "Planilha Importada",
    }
    dados_limpos["origem_registro"] = dados_limpos["origem_registro"].apply(
        lambda valor: mapeamento_origem.get(normalizar_chave_texto(valor), "ERP")
    )

    dados_limpos["fornecedor"] = aplicar_formato_titulo_serie(
        dados_limpos["fornecedor"].fillna("Fornecedor nao informado")
    )
    dados_limpos["responsavel"] = aplicar_formato_titulo_serie(
        dados_limpos["responsavel"]
    )

    # Registros de perda precisam manter motivo informado; os demais recebem uma
    # marcacao neutra para evitar nulos desnecessarios nas agregacoes.
    mascara_perda = dados_limpos["tipo_movimentacao"].eq("Perda")
    dados_limpos.loc[mascara_perda, "motivo_perda"] = (
        dados_limpos.loc[mascara_perda, "motivo_perda"]
        .fillna("Nao informado")
        .apply(lambda valor: str(valor).title())
    )
    dados_limpos.loc[~mascara_perda, "motivo_perda"] = "Nao se aplica"

    return dados_limpos


def limpar_dados(dados: pd.DataFrame) -> pd.DataFrame:
    """Limpa, corrige e padroniza a base bruta.

    Parametros:
        dados: DataFrame lido diretamente do CSV bruto.

    Retorno:
        DataFrame limpo e pronto para enriquecimento.

    Efeitos colaterais:
        Nenhum.
    """

    dados_limpos = dados.copy()
    dados_limpos.columns = normalizar_nomes_colunas(dados_limpos.columns)
    dados_limpos = limpar_colunas_categoricas(dados_limpos)

    dados_limpos["data_movimentacao"] = pd.to_datetime(
        dados_limpos["data_movimentacao"],
        format="%d/%m/%Y %H:%M",
        errors="coerce",
    )

    colunas_numericas = [
        "quantidade",
        "custo_unitario",
        "valor_movimentacao",
        "dias_para_validade",
        "estoque_minimo",
        "saldo_apos_movimentacao",
    ]
    for coluna in colunas_numericas:
        dados_limpos[coluna] = pd.to_numeric(dados_limpos[coluna], errors="coerce")

    dados_limpos["quantidade"] = dados_limpos["quantidade"].fillna(0).abs().round(2)
    dados_limpos["custo_unitario"] = (
        dados_limpos["custo_unitario"].fillna(0).abs().round(2)
    )
    dados_limpos["valor_movimentacao"] = (
        dados_limpos["valor_movimentacao"].fillna(0).abs().round(2)
    )
    dados_limpos["dias_para_validade"] = (
        dados_limpos["dias_para_validade"].fillna(0).round().astype(int)
    )
    dados_limpos["estoque_minimo"] = (
        dados_limpos["estoque_minimo"].fillna(0).clip(lower=0).round().astype(int)
    )
    dados_limpos["saldo_apos_movimentacao"] = (
        dados_limpos["saldo_apos_movimentacao"].fillna(0).clip(lower=0).round(2)
    )

    valor_recalculado = (
        dados_limpos["quantidade"] * dados_limpos["custo_unitario"]
    ).round(2)
    divergencia_valor = (
        dados_limpos["valor_movimentacao"] - valor_recalculado
    ).abs() > 0.05
    dados_limpos.loc[divergencia_valor, "valor_movimentacao"] = valor_recalculado[
        divergencia_valor
    ]

    dados_limpos = dados_limpos.dropna(
        subset=["data_movimentacao", "item", "tipo_movimentacao"]
    )
    dados_limpos = (
        dados_limpos.drop_duplicates()
        .sort_values("data_movimentacao")
        .reset_index(drop=True)
    )

    dados_limpos["status_item"] = dados_limpos.apply(
        lambda linha: classificar_status_item(
            float(linha["saldo_apos_movimentacao"]),
            float(linha["estoque_minimo"]),
            int(linha["dias_para_validade"]),
        ),
        axis=1,
    )

    return dados_limpos


def enriquecer_dados(dados: pd.DataFrame) -> pd.DataFrame:
    """Adiciona colunas derivadas orientadas a estoque e perdas.

    Parametros:
        dados: base limpa de movimentacoes.

    Retorno:
        DataFrame com novas colunas analiticas.

    Efeitos colaterais:
        Nenhum.
    """

    dados_enriquecidos = dados.copy()
    dados_enriquecidos["mes_movimentacao"] = dados_enriquecidos[
        "data_movimentacao"
    ].dt.month
    dados_enriquecidos["nome_mes"] = dados_enriquecidos["mes_movimentacao"].map(
        ROTULOS_MESES
    )
    dados_enriquecidos["dia_semana"] = (
        dados_enriquecidos["data_movimentacao"]
        .dt.day_name()
        .map(ROTULOS_DIAS_SEMANA)
    )
    dados_enriquecidos["hora_movimentacao"] = dados_enriquecidos[
        "data_movimentacao"
    ].dt.hour
    dados_enriquecidos["tipo_fluxo"] = np.where(
        dados_enriquecidos["tipo_movimentacao"].eq("Entrada"), "Entrada", "Saida"
    )
    dados_enriquecidos["perda_registrada"] = dados_enriquecidos[
        "tipo_movimentacao"
    ].eq("Perda")
    dados_enriquecidos["consumo_registrado"] = dados_enriquecidos[
        "tipo_movimentacao"
    ].isin(["Consumo Producao", "Venda"])
    dados_enriquecidos["item_critico"] = (
        dados_enriquecidos["saldo_apos_movimentacao"]
        <= dados_enriquecidos["estoque_minimo"]
    )

    # Faixas de validade deixam claro onde a operacao perde margem para agir
    # antes do vencimento ou da necessidade de descarte.
    condicoes_validade = [
        dados_enriquecidos["dias_para_validade"] <= 0,
        dados_enriquecidos["dias_para_validade"].between(1, 3),
        dados_enriquecidos["dias_para_validade"].between(4, 7),
        dados_enriquecidos["dias_para_validade"].between(8, 15),
    ]
    faixas_validade = [
        "Vencido",
        "1 a 3 dias",
        "4 a 7 dias",
        "8 a 15 dias",
    ]
    dados_enriquecidos["faixa_validade"] = np.select(
        condicoes_validade, faixas_validade, default="Acima de 15 dias"
    )
    dados_enriquecidos["custo_perda"] = np.where(
        dados_enriquecidos["perda_registrada"],
        dados_enriquecidos["valor_movimentacao"],
        0.0,
    )

    valor_total_por_item = dados_enriquecidos.groupby("item")[
        "valor_movimentacao"
    ].transform("sum")
    custo_total_perda_por_item = dados_enriquecidos.groupby("item")[
        "custo_perda"
    ].transform("sum")
    dados_enriquecidos["percentual_perda_item"] = np.where(
        valor_total_por_item > 0,
        (custo_total_perda_por_item / valor_total_por_item * 100).round(2),
        0.0,
    )

    return dados_enriquecidos


def preparar_tabela_contagem(serie: pd.Series, rotulo_indice: str) -> pd.DataFrame:
    """Gera uma tabela de contagem ordenada por frequencia.

    Parametros:
        serie: serie categorica a ser agregada.
        rotulo_indice: nome da coluna resultante para a categoria.

    Retorno:
        DataFrame com categoria e quantidade.

    Efeitos colaterais:
        Nenhum.
    """

    tabela = (
        serie.value_counts(dropna=False)
        .rename_axis(rotulo_indice)
        .reset_index(name="quantidade")
    )
    return tabela


def preparar_tabela_soma(
    dados: pd.DataFrame,
    coluna_grupo: str,
    coluna_valor: str,
    nome_coluna_saida: str,
) -> pd.DataFrame:
    """Gera uma tabela de soma agregada por uma categoria.

    Parametros:
        dados: base que sera agregada.
        coluna_grupo: categoria usada no agrupamento.
        coluna_valor: medida numerica a ser somada.
        nome_coluna_saida: nome da coluna numerica de saida.

    Retorno:
        DataFrame com a soma agregada e ordenada.

    Efeitos colaterais:
        Nenhum.
    """

    tabela = (
        dados.groupby(coluna_grupo, as_index=False)[coluna_valor]
        .sum()
        .rename(columns={coluna_valor: nome_coluna_saida})
        .sort_values(nome_coluna_saida, ascending=False)
        .reset_index(drop=True)
    )
    return tabela


def construir_tabelas_analiticas(dados: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Consolida as tabelas usadas no notebook, outputs e insights.

    Parametros:
        dados: base final tratada e enriquecida.

    Retorno:
        Dicionario com os DataFrames analiticos do projeto.

    Efeitos colaterais:
        Nenhum.
    """

    dados_perda = dados[dados["perda_registrada"]].copy()
    dados_consumo = dados[dados["consumo_registrado"]].copy()
    dados_criticos = dados[dados["item_critico"]].copy()
    dados_validade_critica = dados[dados["dias_para_validade"] <= 3].copy()

    resumo_geral = pd.DataFrame(
        [
            {
                "total_movimentacoes": int(len(dados)),
                "entradas": int(dados["tipo_movimentacao"].eq("Entrada").sum()),
                "saidas": int(dados["tipo_fluxo"].eq("Saida").sum()),
                "registros_perda": int(dados["perda_registrada"].sum()),
                "custo_total_perdas": round(float(dados["custo_perda"].sum()), 2),
                "itens_criticos": int(dados["item_critico"].sum()),
                "percentual_registros_criticos": round(
                    float(dados["item_critico"].mean() * 100), 2
                ),
                "valor_total_movimentado": round(
                    float(dados["valor_movimentacao"].sum()), 2
                ),
            }
        ]
    )

    movimentacoes_por_tipo = preparar_tabela_contagem(
        dados["tipo_movimentacao"], "tipo_movimentacao"
    )

    consumo_por_item = (
        dados_consumo.groupby(["item", "unidade_medida"], as_index=False)
        .agg(
            quantidade_consumida=("quantidade", "sum"),
            valor_consumido=("valor_movimentacao", "sum"),
        )
        .sort_values(["quantidade_consumida", "valor_consumido"], ascending=False)
        .reset_index(drop=True)
    )
    consumo_por_item["quantidade_consumida"] = consumo_por_item[
        "quantidade_consumida"
    ].round(2)
    consumo_por_item["valor_consumido"] = consumo_por_item["valor_consumido"].round(2)

    perdas_por_item = (
        dados_perda.groupby(["item", "unidade_medida"], as_index=False)
        .agg(
            quantidade_perdida=("quantidade", "sum"),
            custo_perda=("custo_perda", "sum"),
            ocorrencias=("id_movimentacao", "count"),
        )
        .sort_values(["custo_perda", "quantidade_perdida"], ascending=False)
        .reset_index(drop=True)
    )
    perdas_por_item["quantidade_perdida"] = perdas_por_item[
        "quantidade_perdida"
    ].round(2)
    perdas_por_item["custo_perda"] = perdas_por_item["custo_perda"].round(2)

    perdas_por_categoria = preparar_tabela_soma(
        dados_perda, "categoria_item", "custo_perda", "custo_perda"
    )
    perdas_por_setor = preparar_tabela_soma(
        dados_perda, "setor", "custo_perda", "custo_perda"
    )
    perdas_por_bairro = preparar_tabela_soma(
        dados_perda, "bairro", "custo_perda", "custo_perda"
    )
    perdas_por_motivo = preparar_tabela_soma(
        dados_perda, "motivo_perda", "custo_perda", "custo_perda"
    )

    estoque_critico_por_item = (
        dados_criticos.groupby("item", as_index=False)
        .agg(
            ocorrencias_criticas=("id_movimentacao", "count"),
            saldo_medio=("saldo_apos_movimentacao", "mean"),
        )
        .sort_values("ocorrencias_criticas", ascending=False)
        .reset_index(drop=True)
    )
    estoque_critico_por_item["saldo_medio"] = estoque_critico_por_item[
        "saldo_medio"
    ].round(2)

    custo_perdas_por_unidade = (
        dados_perda.groupby("unidade", as_index=False)
        .agg(
            custo_perda=("custo_perda", "sum"),
            ocorrencias=("id_movimentacao", "count"),
        )
        .sort_values("custo_perda", ascending=False)
        .reset_index(drop=True)
    )
    custo_perdas_por_unidade["custo_perda"] = custo_perdas_por_unidade[
        "custo_perda"
    ].round(2)

    movimentacoes_por_mes = (
        dados.groupby(["mes_movimentacao", "nome_mes"], as_index=False)
        .size()
        .rename(columns={"size": "quantidade"})
        .sort_values("mes_movimentacao")
        .reset_index(drop=True)
    )
    movimentacoes_por_mes["nome_mes"] = movimentacoes_por_mes[
        "mes_movimentacao"
    ].map(ROTULOS_MESES)

    dias_maior_movimentacao = preparar_tabela_contagem(
        dados["dia_semana"], "dia_semana"
    )
    ordem_dias = [
        "Segunda",
        "Terca",
        "Quarta",
        "Quinta",
        "Sexta",
        "Sabado",
        "Domingo",
    ]
    dias_maior_movimentacao["ordem"] = dias_maior_movimentacao["dia_semana"].apply(
        lambda valor: ordem_dias.index(valor) if valor in ordem_dias else 99
    )
    dias_maior_movimentacao = dias_maior_movimentacao.sort_values("ordem").drop(
        columns="ordem"
    )

    horarios_maior_movimentacao = preparar_tabela_contagem(
        dados["hora_movimentacao"], "hora_movimentacao"
    ).sort_values("hora_movimentacao")

    fornecedores_maior_perda = preparar_tabela_soma(
        dados_perda, "fornecedor", "custo_perda", "custo_perda"
    )

    itens_risco_validade = (
        dados_validade_critica.groupby("item", as_index=False)
        .agg(
            ocorrencias=("id_movimentacao", "count"),
            dias_medios_para_validade=("dias_para_validade", "mean"),
        )
        .sort_values(["ocorrencias", "dias_medios_para_validade"], ascending=[False, True])
        .reset_index(drop=True)
    )
    itens_risco_validade["dias_medios_para_validade"] = itens_risco_validade[
        "dias_medios_para_validade"
    ].round(2)

    return {
        "resumo_geral": resumo_geral,
        "movimentacoes_por_tipo": movimentacoes_por_tipo,
        "consumo_por_item": consumo_por_item,
        "perdas_por_item": perdas_por_item,
        "perdas_por_categoria": perdas_por_categoria,
        "perdas_por_setor": perdas_por_setor,
        "perdas_por_bairro": perdas_por_bairro,
        "perdas_por_motivo": perdas_por_motivo,
        "estoque_critico_por_item": estoque_critico_por_item,
        "custo_perdas_por_unidade": custo_perdas_por_unidade,
        "movimentacoes_por_mes": movimentacoes_por_mes,
        "dias_maior_movimentacao": dias_maior_movimentacao,
        "horarios_maior_movimentacao": horarios_maior_movimentacao,
        "fornecedores_maior_perda": fornecedores_maior_perda,
        "itens_risco_validade": itens_risco_validade,
    }


def salvar_grafico_barras(
    dados_grafico: pd.DataFrame,
    coluna_x: str,
    coluna_y: str,
    titulo: str,
    rotulo_x: str,
    rotulo_y: str,
    caminho_saida: Path,
    cor: str,
    horizontal: bool = False,
) -> None:
    """Salva um grafico de barras em arquivo PNG.

    Parametros:
        dados_grafico: tabela usada na visualizacao.
        coluna_x: coluna categorial.
        coluna_y: coluna numerica.
        titulo: titulo do grafico.
        rotulo_x: rotulo do eixo x.
        rotulo_y: rotulo do eixo y.
        caminho_saida: caminho final do arquivo de imagem.
        cor: cor principal das barras.
        horizontal: define se o grafico sera horizontal.

    Retorno:
        None.

    Efeitos colaterais:
        Escreve um arquivo PNG no caminho informado.
    """

    figura, eixo = plt.subplots(figsize=(10, 6))

    if horizontal:
        eixo.barh(dados_grafico[coluna_x], dados_grafico[coluna_y], color=cor)
        eixo.set_xlabel(rotulo_y)
        eixo.set_ylabel(rotulo_x)
        eixo.invert_yaxis()
        eixo.grid(axis="x", linestyle="--", alpha=0.25)
    else:
        eixo.bar(dados_grafico[coluna_x], dados_grafico[coluna_y], color=cor)
        eixo.set_xlabel(rotulo_x)
        eixo.set_ylabel(rotulo_y)
        eixo.tick_params(axis="x", rotation=25)
        eixo.grid(axis="y", linestyle="--", alpha=0.25)

    eixo.set_title(titulo, fontsize=14, weight="bold")
    figura.tight_layout()
    figura.savefig(caminho_saida, dpi=150, bbox_inches="tight")
    plt.close(figura)


def gerar_graficos(
    dados: pd.DataFrame, analises: dict[str, pd.DataFrame], diretorio_outputs: Path
) -> None:
    """Gera e salva os graficos principais da analise.

    Parametros:
        dados: base enriquecida usada na visualizacao.
        analises: dicionario com as tabelas agregadas.
        diretorio_outputs: pasta onde os graficos serao salvos.

    Retorno:
        None.

    Efeitos colaterais:
        Salva arquivos PNG na pasta de outputs.
    """

    plt.switch_backend("Agg")

    salvar_grafico_barras(
        analises["perdas_por_item"].head(10),
        "item",
        "custo_perda",
        "Custo de perda por item",
        "Item",
        "Custo de perda (R$)",
        diretorio_outputs / "grafico_perda_item.png",
        "#b42318",
        horizontal=True,
    )
    salvar_grafico_barras(
        analises["perdas_por_categoria"],
        "categoria_item",
        "custo_perda",
        "Custo de perda por categoria",
        "Categoria",
        "Custo de perda (R$)",
        diretorio_outputs / "grafico_perda_categoria.png",
        "#155eef",
    )
    salvar_grafico_barras(
        analises["estoque_critico_por_item"].head(10),
        "item",
        "ocorrencias_criticas",
        "Ocorrencia de estoque critico por item",
        "Item",
        "Ocorrencia",
        diretorio_outputs / "grafico_estoque_critico.png",
        "#e04f16",
        horizontal=True,
    )
    salvar_grafico_barras(
        analises["movimentacoes_por_tipo"],
        "tipo_movimentacao",
        "quantidade",
        "Movimentacao por tipo",
        "Tipo de movimentacao",
        "Quantidade",
        diretorio_outputs / "grafico_movimentacao_tipo.png",
        "#0a7d57",
    )
    salvar_grafico_barras(
        analises["custo_perdas_por_unidade"],
        "unidade",
        "custo_perda",
        "Custo de perda por unidade",
        "Unidade",
        "Custo de perda (R$)",
        diretorio_outputs / "grafico_custo_perda_unidade.png",
        "#7a5af8",
    )

    # Ordenar o mes evita que a visualizacao perca a sequencia cronologica.
    figura, eixo = plt.subplots(figsize=(10, 5))
    eixo.plot(
        analises["movimentacoes_por_mes"]["nome_mes"],
        analises["movimentacoes_por_mes"]["quantidade"],
        marker="o",
        color="#1f2937",
        linewidth=2,
    )
    eixo.set_title("Evolucao mensal da movimentacao", fontsize=14, weight="bold")
    eixo.set_xlabel("Mes")
    eixo.set_ylabel("Quantidade")
    eixo.grid(axis="y", linestyle="--", alpha=0.25)
    figura.tight_layout()
    figura.savefig(
        diretorio_outputs / "grafico_movimentacao_mes.png",
        dpi=150,
        bbox_inches="tight",
    )
    plt.close(figura)


def exportar_analise(
    analises: dict[str, pd.DataFrame],
    dados_enriquecidos: pd.DataFrame,
    diretorio_outputs: Path,
) -> None:
    """Exporta as tabelas analiticas e a base tratada para CSV.

    Parametros:
        analises: dicionario com as tabelas consolidadas.
        dados_enriquecidos: base final tratada e enriquecida.
        diretorio_outputs: pasta de destino dos arquivos.

    Retorno:
        None.

    Efeitos colaterais:
        Salva arquivos CSV na pasta de outputs.
    """

    arquivos_para_exportar = {
        "resumo_geral.csv": analises["resumo_geral"],
        "movimentacao_por_tipo.csv": analises["movimentacoes_por_tipo"],
        "consumo_por_item.csv": analises["consumo_por_item"],
        "perda_por_item.csv": analises["perdas_por_item"],
        "perda_por_categoria.csv": analises["perdas_por_categoria"],
        "perda_por_setor.csv": analises["perdas_por_setor"],
        "perda_por_bairro.csv": analises["perdas_por_bairro"],
        "perda_por_motivo.csv": analises["perdas_por_motivo"],
        "estoque_critico_por_item.csv": analises["estoque_critico_por_item"],
        "custo_perda_por_unidade.csv": analises["custo_perdas_por_unidade"],
        "base_enriquecida.csv": dados_enriquecidos,
    }

    # Aqui eu salvo o que mais ajuda a contar a historia do projeto no portfolio.
    for nome_arquivo, quadro_dados in arquivos_para_exportar.items():
        quadro_dados.to_csv(diretorio_outputs / nome_arquivo, index=False, encoding="utf-8")


def gerar_insights_negocio(analises: dict[str, pd.DataFrame]) -> list[str]:
    """Transforma as tabelas consolidadas em uma conclusao curta de negocio.

    Parametros:
        analises: dicionario com as agregacoes principais do projeto.

    Retorno:
        Lista de frases com insight de negocio.

    Efeitos colaterais:
        Nenhum.
    """

    principal_item_perda = analises["perdas_por_item"].iloc[0]
    principal_categoria_perda = analises["perdas_por_categoria"].iloc[0]
    principal_setor_perda = analises["perdas_por_setor"].iloc[0]
    principal_unidade_perda = analises["custo_perdas_por_unidade"].iloc[0]
    principal_item_critico = analises["estoque_critico_por_item"].iloc[0]
    principal_risco_validade = analises["itens_risco_validade"].iloc[0]

    return [
        f"O item com maior custo de perda foi '{principal_item_perda['item']}', com R$ {principal_item_perda['custo_perda']:.2f}. Aqui, eu vejo um ponto claro para revisar compra, armazenagem e giro.",
        f"A categoria que mais pesou no custo de perda foi '{principal_categoria_perda['categoria_item']}', somando R$ {principal_categoria_perda['custo_perda']:.2f}. Isso mostra onde o estoque perde mais eficiencia financeira.",
        f"O setor '{principal_setor_perda['setor']}' concentrou o maior custo de perda, com R$ {principal_setor_perda['custo_perda']:.2f}. Vale olhar com mais cuidado a rotina de preparo e acondicionamento.",
        f"A unidade '{principal_unidade_perda['unidade']}' foi a mais impactada, com R$ {principal_unidade_perda['custo_perda']:.2f} em perda. Para mim, esse e o primeiro ponto de acompanhamento em Guaratingueta.",
        f"O item '{principal_item_critico['item']}' apareceu {int(principal_item_critico['ocorrencias_criticas'])} vezes em estoque critico. Isso reforca a necessidade de ajustar a reposicao.",
        f"'{principal_risco_validade['item']}' foi o item mais presente perto do vencimento, com {int(principal_risco_validade['ocorrencias'])} ocorrencia. Isso indica espaco para melhorar o giro e o controle de validade.",
    ]


def salvar_insights(insights_negocio: list[str], diretorio_outputs: Path) -> None:
    """Salva a conclusao de negocio em um arquivo Markdown.

    Parametros:
        insights_negocio: lista de frases produzidas a partir da analise.
        diretorio_outputs: pasta de destino do arquivo.

    Retorno:
        None.

    Efeitos colaterais:
        Cria ou sobrescreve o arquivo de conclusao de negocio.
    """

    linhas_documento = ["# Conclusao de negocio", ""]
    for posicao, insight in enumerate(insights_negocio, start=1):
        linhas_documento.append(f"{posicao}. {insight}")
    (diretorio_outputs / "conclusao_negocio.md").write_text(
        "\n".join(linhas_documento), encoding="utf-8"
    )


def executar_pipeline(
    caminho_dados: Path = CAMINHO_DADOS,
    diretorio_outputs: Path = DIRETORIO_OUTPUTS,
    gerar_se_ausente: bool = True,
) -> dict[str, Any]:
    """Executa o fluxo completo de dados do projeto.

    Parametros:
        caminho_dados: caminho do CSV de entrada.
        diretorio_outputs: pasta onde os artefatos finais serao salvos.
        gerar_se_ausente: define se o dataset ficticio deve ser criado quando o
            arquivo de entrada nao existir.

    Retorno:
        Dicionario com bases intermediarias, tabelas analiticas e insights.

    Efeitos colaterais:
        Pode gerar o CSV bruto, salvar CSVs analiticos, salvar graficos e
        registrar conclusoes em Markdown.
    """

    garantir_diretorios()

    if gerar_se_ausente and not caminho_dados.exists():
        gerar_base_ficticia(caminho_dados)

    dados_brutos = pd.read_csv(caminho_dados, encoding="utf-8-sig")
    dados_tratados = limpar_dados(dados_brutos)
    dados_enriquecidos = enriquecer_dados(dados_tratados)
    analises = construir_tabelas_analiticas(dados_enriquecidos)

    exportar_analise(analises, dados_enriquecidos, diretorio_outputs)
    gerar_graficos(dados_enriquecidos, analises, diretorio_outputs)
    insights_negocio = gerar_insights_negocio(analises)
    salvar_insights(insights_negocio, diretorio_outputs)

    return {
        "dados_brutos": dados_brutos,
        "dados_tratados": dados_tratados,
        "dados_enriquecidos": dados_enriquecidos,
        "analises": analises,
        "insights_negocio": insights_negocio,
    }


def principal() -> None:
    """Executa o pipeline e imprime um resumo no terminal.

    Parametros:
        Nenhum.

    Retorno:
        None.

    Efeitos colaterais:
        Executa todo o pipeline e escreve um resumo no terminal.
    """

    resultados = executar_pipeline()
    resumo_geral = resultados["analises"]["resumo_geral"]
    print("Analise concluida com sucesso.")
    print(resumo_geral.to_string(index=False))


if __name__ == "__main__":
    principal()
