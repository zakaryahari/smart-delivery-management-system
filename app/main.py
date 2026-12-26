import logging

from fastapi import FastAPI

from app.core.config import settings
from app.modules.chatbot.router import router as chatbot_router
from app.core.handlers import register_handlers
from app.modules.zones.router import router as zones_router
from app.modules.clients.router import router as clients_router
from app.modules.destinataires.router import router as destinataires_router
from app.modules.livreurs.router import router as livreurs_router
from app.modules.colis.router import router as colis_router
from app.modules.historique.router import router as historique_router
from app.modules.auth.router import router as auth_router
from app.modules.colis.public import router as public_router

logging.basicConfig(level=logging.INFO)

app = FastAPI(title=settings.app_name, version="1.0.0")
register_handlers(app)
app.include_router(chatbot_router)
app.include_router(zones_router)
app.include_router(clients_router)
app.include_router(destinataires_router)
app.include_router(livreurs_router)
app.include_router(colis_router)
app.include_router(historique_router)
app.include_router(auth_router)
app.include_router(auth_router, prefix="/api/v1", include_in_schema=False)
app.include_router(public_router)


@app.get("/")
def root():
    return {"message": "Welcome to SDMS API"}


@app.get("/health")
def health():
    return {"status": "healthy"}
