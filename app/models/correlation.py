from pydantic import BaseModel


class TaxClassification(BaseModel):
    cClassTrib: str
    nome_cClassTrib: str


class OperationConfiguration(BaseModel):
    ps_onerosa: str | None = None
    adq_exterior: str | None = None
    codigo_atividade_sn: str | None = None
    descricao_atividade_sn: str | None = None
    cIndOp: str
    local_incidencia_ibs: str
    classificacoes_tributarias: list[TaxClassification]


class NbsService(BaseModel):
    codigo: str | None
    descricao: str
    configuracoes_operacionais: list[OperationConfiguration]


class CorrelationResponse(BaseModel):
    item_lc_116: str
    descricao_item: str
    servicos_nbs: list[NbsService]
