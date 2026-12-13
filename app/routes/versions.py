from fastapi import APIRouter

from app.models.responses import VersionSummary
from app.services import loader

router = APIRouter()


@router.get("/versions", response_model=list[VersionSummary])
def list_versions():
    return [
        {"version": version, "total_itens": loader.count_items(version)}
        for version in loader.get_versions()
    ]
