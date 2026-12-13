import json
import unicodedata
from pathlib import Path

from pydantic import ValidationError

from app.models.correlation import CorrelationResponse

DATA_DIR = Path(__file__).resolve().parent.parent.parent / "data" / "processed"

_versions = {}


def load_data(data_dir=DATA_DIR):
    if not data_dir.is_dir():
        raise FileNotFoundError(f"Pasta de dados não encontrada: {data_dir}")

    loaded = {}
    for json_file in sorted(data_dir.glob("*/correlacao.json")):
        loaded[json_file.parent.name] = build_indexes(read_items(json_file), json_file)

    _versions.clear()
    _versions.update(loaded)


def read_items(json_file):
    try:
        items = json.loads(json_file.read_text(encoding="utf-8"))
        for item in items:
            CorrelationResponse.model_validate(item)
    except (json.JSONDecodeError, ValidationError, TypeError) as error:
        raise ValueError(f"Arquivo de correlação inválido: {json_file}\n{error}") from error
    return items


def build_indexes(items, json_file):
    by_lc116 = {}
    by_nbs = {}
    by_class_trib = {}

    for item in items:
        code = item["item_lc_116"]
        if code in by_lc116:
            raise ValueError(f"Item {code} repetido em {json_file}")
        by_lc116[code] = item

        for nbs in item["servicos_nbs"]:
            if nbs["codigo"]:
                by_nbs.setdefault(nbs["codigo"], []).append({
                    "item_lc_116": code,
                    "descricao_item": item["descricao_item"],
                    "descricao_nbs": nbs["descricao"],
                    "configuracoes_operacionais": nbs["configuracoes_operacionais"],
                })

            for operation in nbs["configuracoes_operacionais"]:
                for classification in operation["classificacoes_tributarias"]:
                    entry = by_class_trib.setdefault(classification["cClassTrib"], {
                        "cClassTrib": classification["cClassTrib"],
                        "nome_cClassTrib": classification["nome_cClassTrib"],
                        "ocorrencias": [],
                    })
                    entry["ocorrencias"].append({
                        "item_lc_116": code,
                        "descricao_item": item["descricao_item"],
                        "codigo_nbs": nbs["codigo"],
                        "descricao_nbs": nbs["descricao"],
                        "cIndOp": operation["cIndOp"],
                        "local_incidencia_ibs": operation["local_incidencia_ibs"],
                    })

    return {"lc116": by_lc116, "nbs": by_nbs, "class_trib": by_class_trib}


def get_versions():
    return sorted(_versions)


def version_exists(version):
    return version in _versions


def count_items(version):
    return len(_versions[version]["lc116"])


def get_by_lc116(version, code):
    return _versions[version]["lc116"].get(code)


def list_lc116_items(version, search=None):
    items = _versions[version]["lc116"].values()
    if search:
        term = simplify_text(search)
        items = [item for item in items if term in simplify_text(item["descricao_item"])]

    return [
        {
            "item_lc_116": item["item_lc_116"],
            "descricao_item": item["descricao_item"],
            "total_nbs": len(item["servicos_nbs"]),
        }
        for item in items
    ]


def get_by_nbs(version, code):
    usages = _versions[version]["nbs"].get(code)
    if usages is None:
        return None
    return {"codigo": code, "itens_lc_116": usages}


def get_by_class_trib(version, code):
    return _versions[version]["class_trib"].get(code)


def simplify_text(text):
    without_accents = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    return " ".join(without_accents.lower().split())
