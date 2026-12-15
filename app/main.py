import logging

from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from app.exceptions import AppException
from app.router import admin, household, worker

logger = logging.getLogger(__name__)

app = FastAPI()


@app.exception_handler(AppException)
async def app_exception_handler(
    request: Request,
    error: AppException,
):
    return JSONResponse(
        status_code=error.status_code,
        headers=error.headers,
        content={
            "status": False,
            "code": error.code,
            "message": error.message,
            "detail": error.code,
        },
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, error: HTTPException):
    code = error.detail if isinstance(error.detail, str) else "HTTP_ERROR"
    message = error.detail if isinstance(error.detail, str) else "Request failed"

    return JSONResponse(
        status_code=error.status_code,
        headers=error.headers,
        content={
            "status": False,
            "code": code,
            "message": message,
            "detail": jsonable_encoder(error.detail),
        },
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    error: RequestValidationError,
):
    validation_errors = jsonable_encoder(error.errors())

    return JSONResponse(
        status_code=422,
        content={
            "status": False,
            "code": "VALIDATION_ERROR",
            "message": "Request validation failed",
            "detail": validation_errors,
            "errors": validation_errors,
        },
    )


@app.exception_handler(Exception)
async def unexpected_exception_handler(
    request: Request,
    error: Exception,
):
    logger.error(
        "Unhandled exception while processing %s %s",
        request.method,
        request.url.path,
        exc_info=(type(error), error, error.__traceback__),
    )

    return JSONResponse(
        status_code=500,
        content={
            "status": False,
            "code": "INTERNAL_SERVER_ERROR",
            "message": "An unexpected error occurred",
            "detail": "INTERNAL_SERVER_ERROR",
        },
    )


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173",
        "http://localhost:8000",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:8000",
        "http://10.239.245.28:5173",
        "http://10.239.245.28:8000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {"message": "Server is running"}


app.include_router(household.router, prefix="/household")
app.include_router(worker.router, prefix="/worker")
app.include_router(admin.router, prefix="/admin")

from fastapi.routing import APIWebSocketRoute

for route in app.routes:
        if isinstance(route, APIWebSocketRoute):
                printf("Web socket route:",route.path,flush=true)