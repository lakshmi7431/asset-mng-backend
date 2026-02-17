from pathlib import Path
import sys

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from apps.users.routes import router as users_router
from apps.organizations.routes import router as organizations_router
from exceptions.custom_exceptions import (
    CustomException,
    custom_exception_handler_of_request_validation_error
)

app = FastAPI()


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


app.include_router(users_router, prefix="/api")
app.include_router(organizations_router, prefix="/api")
