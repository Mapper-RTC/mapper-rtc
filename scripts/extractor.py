from openpyxl import load_workbook

NOME_DA_ABA = "tabela geral"

COLUNAS_OBRIGATORIAS = [
    "Item LC 116",
    "Descrição Item",
    "NBS",
    "DESCRIÇÃO NBS",
    "INDOP",
    "Local incidência IBS",
    "cClassTrib",
    "nome cClassTrib",
]

COLUNAS_LAYOUT_ANTIGO = ["PS ONEROSA? (S/N)", "ADQ EXTERIOR? (S/N)"]
COLUNAS_LAYOUT_NOVO = ["COD_ATIV_SN", "DESCRIÇÃO ATIV_SN"]


def ler_planilha(caminho):
    valores = ler_valores_das_celulas(caminho)
    aba = load_workbook(caminho)[NOME_DA_ABA]
    preencher_celulas_mescladas(aba, valores)

    colunas = encontrar_colunas(valores)

    linhas = []
    for numero_linha in range(2, aba.max_row + 1):
        linha = {}
        for nome, numero_coluna in colunas.items():
            linha[nome] = limpar_valor(valores.get((numero_linha, numero_coluna)))
        if any(linha.values()):
            linhas.append(linha)
    return linhas


def ler_valores_das_celulas(caminho):
    aba = load_workbook(caminho, read_only=True)[NOME_DA_ABA]
    valores = {}
    for numero_linha, linha in enumerate(aba.iter_rows(values_only=True), start=1):
        for numero_coluna, valor in enumerate(linha, start=1):
            if valor is not None:
                valores[(numero_linha, numero_coluna)] = valor
    return valores


def preencher_celulas_mescladas(aba, valores):
    for intervalo in aba.merged_cells.ranges:
        valor_do_topo = valores.get((intervalo.min_row, intervalo.min_col))
        for posicao in intervalo.cells:
            if posicao not in valores:
                valores[posicao] = valor_do_topo


def encontrar_colunas(valores):
    cabecalho = {}
    for (numero_linha, numero_coluna), valor in valores.items():
        if numero_linha == 1:
            cabecalho[str(valor).strip()] = numero_coluna

    faltando = [nome for nome in COLUNAS_OBRIGATORIAS if nome not in cabecalho]
    if faltando:
        raise ValueError(f"Colunas obrigatórias ausentes na aba '{NOME_DA_ABA}': {faltando}")

    if all(nome in cabecalho for nome in COLUNAS_LAYOUT_NOVO):
        colunas_extras = COLUNAS_LAYOUT_NOVO
    elif all(nome in cabecalho for nome in COLUNAS_LAYOUT_ANTIGO):
        colunas_extras = COLUNAS_LAYOUT_ANTIGO
    else:
        raise ValueError("A planilha não tem as colunas de operação onerosa/exterior nem as do Simples Nacional")

    return {nome: cabecalho[nome] for nome in COLUNAS_OBRIGATORIAS + colunas_extras}


def limpar_valor(valor):
    if valor is None:
        return None
    if isinstance(valor, float) and valor.is_integer():
        valor = int(valor)
    texto = " ".join(str(valor).split())
    return texto or None
