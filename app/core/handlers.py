import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError
from starlette.exceptions import HTTPException

from app.core.exceptions import BusinessError

logger = logging.getLogger(__name__)


def error_response(status, code, message):
    return JSONResponse(
        status_code=status,
        content={"error": {"code": code, "message": message}},
    )


def register_handlers(app: FastAPI):
    @app.exception_handler(BusinessError)
    async def business_error(request: Request, exc: BusinessError):
        if exc.status_code == 401:
            return JSONResponse(
                status_code=401,
                content={"error": {"code": exc.code, "message": str(exc)}},
                headers={"WWW-Authenticate": "Bearer"},
            )
        return error_response(exc.status_code, exc.code, str(exc))

    @app.exception_handler(RequestValidationError)
    async def validation_error(request: Request, exc: RequestValidationError):
        return error_response(422, "VALIDATION_ERROR", "Données invalides")

    @app.exception_handler(IntegrityError)
    async def integrity_error(request: Request, exc: IntegrityError):
        return error_response(
            409, "DATA_CONFLICT", "Conflit avec les données existantes"
        )

    @app.exception_handler(HTTPException)
    async def http_error(request: Request, exc: HTTPException):
        message = exc.detail if isinstance(exc.detail, str) else "Erreur HTTP"
        return JSONResponse(
            status_code=exc.status_code,
            content={"error": {"code": "HTTP_ERROR", "message": message}},
            headers=exc.headers,
        )

    @app.exception_handler(Exception)
    async def unexpected_error(request: Request, exc: Exception):
        logger.error("Erreur serveur", exc_info=exc)
        return error_response(
            500, "INTERNAL_ERROR", "Erreur interne du serveur"
        )
