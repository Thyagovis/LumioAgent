import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from Exceptions.InvoiceExecptions import (
    FileTooLargeError,
    InvalidContentError,
    InvalidFileError,
    UnsupportedFileTypeError,
)
from Exceptions.ModelExceptions import (
    ModelBadGatewayException,
    ModelContextTooLargeException,
    ModelRateLimitException,
    ModelTimeoutException,
    ModelUnavailableException,
)

logger = logging.getLogger(__name__)

EXCEPTION_STATUS_MAP: dict[type[Exception], int] = {
    UnsupportedFileTypeError: 415,
    FileTooLargeError: 413,
    InvalidFileError: 400,
    InvalidContentError: 422,
    ModelContextTooLargeException: 413,
    ModelRateLimitException: 429,
    ModelBadGatewayException: 502,
    ModelUnavailableException: 503,
    ModelTimeoutException: 504,
}


def register_exception_handlers(app: FastAPI) -> None:
    for exc_type, status_code in EXCEPTION_STATUS_MAP.items():
        async def _handler(
            request: Request,
            exc: Exception,
            _status_code: int = status_code,
        ) -> JSONResponse:
            if _status_code >= 500:
                logger.error(
                    "Erro externo/infra em %s %s (%s): %s",
                    request.method,
                    request.url.path,
                    type(exc).__name__,
                    exc,
                    exc_info=exc,
                )
            else:
                logger.warning(
                    "Erro tratado em %s %s (%s): %s",
                    request.method,
                    request.url.path,
                    type(exc).__name__,
                    exc,
                )
            return JSONResponse(status_code=_status_code, content={"detail": str(exc)})

        app.add_exception_handler(exc_type, _handler)

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        logger.exception(
            "Erro inesperado em %s %s",
            request.method,
            request.url.path,
        )
        return JSONResponse(
            status_code=500,
            content={"detail": "Erro interno inesperado ao processar a requisição."},
        )
