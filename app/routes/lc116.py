from fastapi import APIRouter

from app.errors import ApiError, check_version, invalid_code, not_found
from app.models.correlation import CorrelationResponse
from app.models.responses import Lc116ItemSummary
from app.services import loader
from app.services.codes import normalize_lc116_code

router = APIRouter()


@router.get("/{version}/lc116", response_model=list[Lc116ItemSummary])
def list_lc116_items(version: str, search: str | None = None):
    check_version(version)

    if search is not None and len(search.strip()) < 3:
        raise ApiError(
            400,
            "SEARCH_TOO_SHORT",
            "A busca precisa ter pelo menos 3 letras.",
            search=search,
        )

    return loader.list_lc116_items(version, search)


@router.get("/{version}/lc116/{code}", response_model=CorrelationResponse)
def get_lc116_item(version: str, code: str):
    check_version(version)

    item_code = normalize_lc116_code(code)
    if item_code is None:
        raise invalid_code("LC116", code, "XX.XX ou XX.XX.XX", "01.01")

    item = loader.get_by_lc116(version, item_code)
    if item is None:
        raise not_found("LC116", item_code, version)

    return item
