from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.db import Base, engine
from app.routes.issues import router as issues_router
from app.routes.web import router as web_router

Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.APP_NAME)
STATIC_DIR = Path(__file__).resolve().parent / "static"
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

app.include_router(web_router)
app.include_router(issues_router)


@app.get("/health")
def health_check():
    return {"status": "ok"}
