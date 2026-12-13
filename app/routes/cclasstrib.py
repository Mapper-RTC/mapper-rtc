from fastapi import APIRouter

from app.errors import check_version, invalid_code, not_found
from app.models.responses import ClassTribResponse
from app.services import loader
from app.services.codes import normalize_six_digit_code

router = APIRouter()


@router.get("/{version}/cclasstrib/{code}", response_model=ClassTribResponse)
def get_class_trib(version: str, code: str):
    check_version(version)

    class_trib = normalize_six_digit_code(code)
    if class_trib is None:
        raise invalid_code("CCLASSTRIB", code, "6 dígitos", "200039")

    result = loader.get_by_class_trib(version, class_trib)
    if result is None:
        raise not_found("CCLASSTRIB", class_trib, version)

    return result
