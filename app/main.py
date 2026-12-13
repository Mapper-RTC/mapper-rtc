from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.errors import register_error_handlers
from app.routes import cclasstrib, lc116, nbs, versions
from app.services import loader

SITE_DIR = Path(__file__).resolve().parent.parent / "site"


@asynccontextmanager
async def lifespan(app: FastAPI):
    loader.load_data()
    yield


app = FastAPI(
    title="Mapper RTC",
    version="v1.0.0",
    lifespan=lifespan,
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)

register_error_handlers(app)

app.include_router(versions.router)
app.include_router(lc116.router)
app.include_router(nbs.router)
app.include_router(cclasstrib.router)

app.mount("/site", StaticFiles(directory=SITE_DIR), name="site")


@app.get("/", include_in_schema=False)
def home_page():
    return FileResponse(SITE_DIR / "index.html")
