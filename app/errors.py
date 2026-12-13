import logging

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.services import loader

logger = logging.getLogger("uvicorn.error")


class ApiError(Exception):
    def __init__(self, status_code, code, message, **extra):
        super().__init__(message)
        self.status_code = status_code
        self.code = code
        self.message = message
        self.extra = extra


def error_response(request, status_code, code, message, **extra):
    return JSONResponse(
        status_code=status_code,
        content={
            "detail": {
                "status": status_code,
                "code": code,
                "message": message,
                "path": request.url.path,
                **extra,
            }
        },
    )


def check_version(version):
    if not loader.version_exists(version):
        raise ApiError(
            404,
            "VERSION_NOT_FOUND",
            f"A versão '{version}' não existe. Use uma das versões disponíveis.",
            available_versions=loader.get_versions(),
        )


def invalid_code(code_type, code, expected_format, example):
    return ApiError(
        400,
        f"INVALID_{code_type}_CODE",
        f"O código '{code}' não é um {code_type} válido. Formato esperado: {expected_format}.",
        code_searched=code,
        example=example,
    )


def not_found(code_type, code, version):
    return ApiError(
        404,
        f"{code_type}_NOT_FOUND",
        f"O código '{code}' não aparece no Anexo VIII da versão '{version}'.",
        code_searched=code,
        version_searched=version,
    )


async def handle_api_error(request: Request, error: ApiError):
    return error_response(request, error.status_code, error.code, error.message, **error.extra)


async def handle_http_error(request: Request, error: StarletteHTTPException):
    if error.status_code == 404:
        return error_response(request, 404, "ROUTE_NOT_FOUND", "Esse endereço não existe. Veja a lista de endpoints na página inicial.")
    if error.status_code == 405:
        return error_response(request, 405, "METHOD_NOT_ALLOWED", f"O método {request.method} não é aceito aqui. A API só aceita GET.")
    return error_response(request, error.status_code, "HTTP_ERROR", str(error.detail))


async def handle_validation_error(request: Request, error: RequestValidationError):
    problems = []
    for problem in error.errors():
        problems.append({
            "field": ".".join(str(part) for part in problem["loc"]),
            "message": problem["msg"],
        })
    return error_response(request, 422, "VALIDATION_ERROR", "Algum parâmetro da requisição é inválido.", errors=problems)


async def handle_unexpected_error(request: Request, error: Exception):
    logger.exception("Erro inesperado em %s", request.url.path)
    return error_response(request, 500, "INTERNAL_SERVER_ERROR", "Aconteceu um erro inesperado no servidor. Tente novamente mais tarde.")


def register_error_handlers(app):
    app.add_exception_handler(ApiError, handle_api_error)
    app.add_exception_handler(StarletteHTTPException, handle_http_error)
    app.add_exception_handler(RequestValidationError, handle_validation_error)
    app.add_exception_handler(Exception, handle_unexpected_error)
