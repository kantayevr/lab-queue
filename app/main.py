from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import models  # noqa: F401  (registers tables on Base.metadata)
from app.database import Base, engine
from app.routers import entries, pages, sessions


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="LabQueue",
    description="Queue for lab defenses and assignment submissions",
    version="0.1.0",
    lifespan=lifespan,
)
app.include_router(sessions.router)
app.include_router(entries.router)
app.include_router(pages.router)


@app.get("/health", tags=["system"])
def health() -> dict[str, str]:
    return {"status": "ok"}
