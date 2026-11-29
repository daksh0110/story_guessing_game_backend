
from typing import Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class ApiResponse(BaseModel, Generic[T]):
    success: bool
    message: str
    data: T | None = None


def ok(message: str = "Success", data: any = None) -> dict:
    return ApiResponse(success=True, message=message, data=data).model_dump(mode="json")
def fail(message: str = "Error", errors: any = None) -> dict:
    return ApiResponse(success=False, message=message, data=errors).model_dump(mode="json")