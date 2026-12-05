"""Domain and HTTP exception classes with structured error handlers."""

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.responses import JSONResponse


class AppError(Exception):
    """Base application exception."""

    def __init__(
        self,
        message: str,
        status_code: int = status.HTTP_400_BAD_REQUEST,
        error_code: str = "app_error",
        details: dict | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.error_code = error_code
        self.details = details or {}


class AuthenticationError(AppError):
    def __init__(self, message: str = "Invalid authentication credentials") -> None:
        super().__init__(message, status.HTTP_401_UNAUTHORIZED, "authentication_error")


class AuthorizationError(AppError):
    def __init__(self, message: str = "Insufficient permissions") -> None:
        super().__init__(message, status.HTTP_403_FORBIDDEN, "authorization_error")


class NotFoundError(AppError):
    def __init__(self, message: str = "Resource not found") -> None:
        super().__init__(message, status.HTTP_404_NOT_FOUND, "not_found")


class ProviderNotConfiguredError(AppError):
    def __init__(self, provider_name: str, details: dict | None = None) -> None:
        super().__init__(
            f"External provider '{provider_name}' is not configured.",
            status.HTTP_503_SERVICE_UNAVAILABLE,
            "provider_not_configured",
            details or {"provider": provider_name},
        )


class LiveTradingDisabledError(AppError):
    def __init__(self) -> None:
        super().__init__(
            "Live trading is disabled by default and isolated from research workflows.",
            status.HTTP_403_FORBIDDEN,
            "live_trading_disabled",
        )


def register_exception_handlers(app: FastAPI) -> None:
    """Register global JSON exception handlers on FastAPI app."""

    @app.exception_handler(AppError)
    async def app_error_handler(_: Request, exc: AppError) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": {
                    "code": exc.error_code,
                    "message": exc.message,
                    "details": exc.details,
                }
            },
        )

    @app.exception_handler(HTTPException)
    async def http_error_handler(_: Request, exc: HTTPException) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": {
                    "code": "http_error",
                    "message": str(exc.detail),
                    "details": {},
                }
            },
        )
