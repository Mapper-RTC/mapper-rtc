import re

COLUNAS_DA_NBS = [
    "COD_ATIV_SN",
    "DESCRIÇÃO ATIV_SN",
    "INDOP",
    "Local incidência IBS",
    "cClassTrib",
    "nome cClassTrib",
]

LOCAIS_DE_INCIDENCIA_EQUIVALENTES = {
    "local evento": "local do evento",
    "local do evento": "local do evento",
    "local da entrega ou da disponibilização": "local da entrega ou disponibilização",
    "local de início do transporte": "local do início do transporte",
}


def montar_correlacoes(linhas):
    itens = []
    item_atual = None
    nbs_atual = None
    valores_da_nbs = {}
    ps_onerosa = None
    adq_exterior = None

    for linha in linhas:
        if linha["Item LC 116"]:
            codigo_item = formatar_item_lc116(linha["Item LC 116"])
            if item_atual is None or item_atual["item_lc_116"] != codigo_item:
                item_atual = novo_item(codigo_item, linha["Descrição Item"])
                itens.append(item_atual)
                nbs_atual = None
                valores_da_nbs = {}

        if item_atual is None:
            continue

        if linha["NBS"] or linha["DESCRIÇÃO NBS"]:
            nbs = procurar_ou_criar_nbs(item_atual, linha["NBS"], linha["DESCRIÇÃO NBS"])
            if nbs is not nbs_atual:
                nbs_atual = nbs
                valores_da_nbs = {}

        if nbs_atual is None:
            continue

        ps_onerosa = linha.get("PS ONEROSA? (S/N)") or ps_onerosa
        adq_exterior = linha.get("ADQ EXTERIOR? (S/N)") or adq_exterior

        for coluna in COLUNAS_DA_NBS:
            if linha.get(coluna):
                valores_da_nbs[coluna] = linha[coluna]

        if not valores_da_nbs.get("INDOP"):
            continue

        operacao = procurar_ou_criar_operacao(nbs_atual, {
            "ps_onerosa": formatar_sim_nao(ps_onerosa),
            "adq_exterior": formatar_sim_nao(adq_exterior),
            "codigo_atividade_sn": valores_da_nbs.get("COD_ATIV_SN"),
            "descricao_atividade_sn": valores_da_nbs.get("DESCRIÇÃO ATIV_SN"),
            "cIndOp": formatar_codigo_de_6_digitos("cIndOp", valores_da_nbs["INDOP"]),
            "local_incidencia_ibs": formatar_local_de_incidencia(valores_da_nbs["Local incidência IBS"]),
        })

        if valores_da_nbs.get("cClassTrib"):
            adicionar_classificacao(
                operacao,
                formatar_codigo_de_6_digitos("cClassTrib", valores_da_nbs["cClassTrib"]),
                valores_da_nbs["nome cClassTrib"],
            )

    return itens


def novo_item(codigo, descricao):
    return {"item_lc_116": codigo, "descricao_item": descricao, "servicos_nbs": []}


def procurar_ou_criar_nbs(item, codigo, descricao):
    codigo = formatar_nbs(codigo)
    for nbs in item["servicos_nbs"]:
        if nbs["codigo"] == codigo and nbs["descricao"] == descricao:
            return nbs

    nbs = {"codigo": codigo, "descricao": descricao, "configuracoes_operacionais": []}
    item["servicos_nbs"].append(nbs)
    return nbs


def procurar_ou_criar_operacao(nbs, dados_da_operacao):
    for operacao in nbs["configuracoes_operacionais"]:
        if all(operacao[campo] == valor for campo, valor in dados_da_operacao.items()):
            return operacao

    operacao = {**dados_da_operacao, "classificacoes_tributarias": []}
    nbs["configuracoes_operacionais"].append(operacao)
    return operacao


def adicionar_classificacao(operacao, codigo, nome):
    for classificacao in operacao["classificacoes_tributarias"]:
        if classificacao["cClassTrib"] == codigo:
            return
    operacao["classificacoes_tributarias"].append({"cClassTrib": codigo, "nome_cClassTrib": nome})


def formatar_item_lc116(codigo):
    if not re.fullmatch(r"\d{2}\.\d{2}(\.\d{2})?", codigo):
        raise ValueError(f"Item da LC 116 inválido na planilha: {codigo!r}")
    return codigo


def formatar_nbs(codigo):
    if codigo is None:
        return None
    if not re.fullmatch(r"\d\.\d{4}\.\d{2}\.\d{2}", codigo):
        raise ValueError(f"Código NBS inválido na planilha: {codigo!r}")
    return codigo


def formatar_codigo_de_6_digitos(campo, codigo):
    if not codigo.isdigit() or len(codigo) > 6:
        raise ValueError(f"{campo} inválido na planilha: {codigo!r}")
    return codigo.zfill(6)


def formatar_sim_nao(valor):
    if valor is None:
        return None
    valor = valor.upper()
    if valor not in ("S", "N"):
        raise ValueError(f"Valor S/N inválido na planilha: {valor!r}")
    return valor


def formatar_local_de_incidencia(local):
    return LOCAIS_DE_INCIDENCIA_EQUIVALENTES.get(local.lower(), local)
