from fastapi import FastAPI

from app.config import settings
from app.db import Base, engine
from app.routes.issues import router as issues_router

Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.APP_NAME)
app.include_router(issues_router)


@app.get("/health")
def health_check():
    return {"status": "ok"}
