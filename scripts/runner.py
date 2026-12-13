import sys
from pathlib import Path

from exporter import salvar_json
from extractor import ler_planilha
from transform import montar_correlacoes

PASTA_DO_PROJETO = Path(__file__).resolve().parent.parent
PASTA_RAW = PASTA_DO_PROJETO / "data" / "raw"
PASTA_PROCESSED = PASTA_DO_PROJETO / "data" / "processed"


def listar_versoes(pasta):
    if not pasta.exists():
        return set()
    return {item.name for item in pasta.iterdir() if item.is_dir()}


def encontrar_planilha(pasta_da_versao):
    planilhas = [arquivo for arquivo in pasta_da_versao.glob("*.xlsx") if not arquivo.name.startswith("~$")]
    if len(planilhas) != 1:
        raise ValueError(f"A pasta {pasta_da_versao} deve ter exatamente 1 planilha .xlsx, mas tem {len(planilhas)}")
    return planilhas[0]


def processar_versao(versao):
    planilha = encontrar_planilha(PASTA_RAW / versao)
    correlacoes = montar_correlacoes(ler_planilha(planilha))
    caminho_saida = PASTA_PROCESSED / versao / "correlacao.json"
    salvar_json(correlacoes, caminho_saida)
    print(f"{versao}: {len(correlacoes)} itens salvos em {caminho_saida}")


def rodar_pipeline(reprocessar_tudo=False):
    if not PASTA_RAW.exists():
        print(f"Pasta não encontrada: {PASTA_RAW}")
        return

    versoes = listar_versoes(PASTA_RAW)
    if not reprocessar_tudo:
        versoes = versoes - listar_versoes(PASTA_PROCESSED)

    if not versoes:
        print("Nenhuma versão nova encontrada (use --force para reprocessar)")
        return

    for versao in sorted(versoes):
        processar_versao(versao)


if __name__ == "__main__":
    rodar_pipeline(reprocessar_tudo="--force" in sys.argv)
