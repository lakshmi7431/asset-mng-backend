import os
from pathlib import Path
import sys

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

from models.base import Base
from settings.db import engine
import models

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from apps.users.routes import router as users_router
from apps.organizations.routes import router as organizations_router
from apps.inventory.routes import router as asset_router
from fastapi.middleware.cors import CORSMiddleware
from exceptions.custom_exceptions import (
    CustomException,
    custom_exception_handler_of_request_validation_error
)

app = FastAPI()

default_cors_origins = [
    "http://localhost:5173",
    "http://localhost:5174",
    "http://localhost:5175",
    "http://localhost:8000",
    "http://127.0.0.1:8000",
]
extra_cors_origins = [
    origin.strip()
    for origin in os.getenv("CORS_ALLOW_ORIGINS", "").split(",")
    if origin.strip()
]
allowed_cors_origins = list(dict.fromkeys(default_cors_origins + extra_cors_origins))

Base.metadata.create_all(bind=engine)
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_cors_origins,
    allow_origin_regex=r"https?://(localhost|127\.0\.0\.1)(:\d+)?",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
@app.exception_handler(CustomException)
async def custom_exception_handler(request: Request, exc: CustomException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "status": exc.custom_status,
            "message": exc.message,
            "data": exc.data
        }
    )


app.add_exception_handler(
    RequestValidationError,
    custom_exception_handler_of_request_validation_error
)


#app.include_router(users_router, prefix="/api/users")
app.include_router(users_router, prefix="/api")
app.include_router(organizations_router, prefix="/api")
app.include_router(asset_router,prefix="/api")
