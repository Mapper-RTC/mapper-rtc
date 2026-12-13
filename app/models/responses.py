from pydantic import BaseModel

from app.models.correlation import OperationConfiguration


class VersionSummary(BaseModel):
    version: str
    total_itens: int


class Lc116ItemSummary(BaseModel):
    item_lc_116: str
    descricao_item: str
    total_nbs: int


class NbsUsage(BaseModel):
    item_lc_116: str
    descricao_item: str
    descricao_nbs: str
    configuracoes_operacionais: list[OperationConfiguration]


class NbsResponse(BaseModel):
    codigo: str
    itens_lc_116: list[NbsUsage]


class ClassTribUsage(BaseModel):
    item_lc_116: str
    descricao_item: str
    codigo_nbs: str | None
    descricao_nbs: str
    cIndOp: str
    local_incidencia_ibs: str


class ClassTribResponse(BaseModel):
    cClassTrib: str
    nome_cClassTrib: str
    ocorrencias: list[ClassTribUsage]
