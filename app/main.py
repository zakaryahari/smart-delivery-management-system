from fastapi import FastAPI

from app.core.config import settings


app = FastAPI(
    title=settings.app_name,
    version="1.0.0"
)


@app.get("/")
def root():
    return {"message": "Welcome to SDMS API"}


@app.get("/health")
def health():
    return {"status": "healthy"}