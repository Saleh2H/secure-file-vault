from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.config import settings
from app.database import create_db_and_tables
from app.routers import auth, files, public_share, share_links


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    create_db_and_tables()
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    yield


app = FastAPI(title=settings.project_name, lifespan=lifespan)
app.include_router(auth.router)
app.include_router(files.router)
app.include_router(share_links.router)
app.include_router(public_share.router)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok", "project": settings.project_name}
