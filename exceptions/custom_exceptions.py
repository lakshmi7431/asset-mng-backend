from typing import Union, Dict
from starlette import status
from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from constants.enums import StatusType


class CustomException(Exception):
    def __init__(self, status_code: int, custom_status: str,  message: str, data: Union[Dict, None] = None):
        self.status_code = status_code
        self.custom_status = custom_status
        self.message = message
        self.data = data

async def custom_exception_handler_of_request_validation_error(request: Request, exc: RequestValidationError):
    exc_str = f'{exc}'.replace('\n', ' ').replace('   ', ' ')

    # or logger.error(f'{exc}')
    # logger.error(request, exc_str)

    print(f"exc==={exc_str}")
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"status": StatusType.ERROR.value, "message": exc_str, "data": None},
    )