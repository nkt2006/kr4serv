from itertools import count
from threading import Lock
from typing import Any

from fastapi import FastAPI, HTTPException, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.requests import Request

from app.exceptions import CustomExceptionA, CustomExceptionB
from app.schemas import (
    ErrorResponse,
    UserIn,
    UserOut,
    ValidatedUser,
    ValidationErrorResponse,
)

app = FastAPI(title="KR4 FastAPI Application")

users_db: dict[int, dict[str, Any]] = {}
known_resources = {1: "resource-1", 2: "resource-2"}

_id_seq = count(start=1)
_id_lock = Lock()


def next_user_id() -> int:
    with _id_lock:
        return next(_id_seq)


def reset_users_store() -> None:
    global _id_seq
    with _id_lock:
        users_db.clear()
        _id_seq = count(start=1)


@app.exception_handler(CustomExceptionA)
async def handle_custom_exception_a(
    request: Request, exc: CustomExceptionA
) -> JSONResponse:
    payload = ErrorResponse(error=exc.message, code=exc.status_code)
    return JSONResponse(status_code=exc.status_code, content=payload.model_dump())


@app.exception_handler(CustomExceptionB)
async def handle_custom_exception_b(
    request: Request, exc: CustomExceptionB
) -> JSONResponse:
    payload = ErrorResponse(error=exc.message, code=exc.status_code)
    return JSONResponse(status_code=exc.status_code, content=payload.model_dump())


@app.exception_handler(RequestValidationError)
async def handle_validation_exception(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    details = []
    for item in exc.errors():
        location = ".".join(str(part) for part in item["loc"] if part != "body")
        details.append(
            {
                "field": location or "body",
                "message": item["msg"],
                "error_type": item["type"],
            }
        )

    payload = ValidationErrorResponse(error="Validation error", code=422, details=details)
    return JSONResponse(status_code=422, content=payload.model_dump())


@app.get("/exceptions/a")
def trigger_custom_exception_a(value: int) -> dict[str, str]:
    if value < 0:
        raise CustomExceptionA("Value must be greater than or equal to 0")
    return {"status": "ok", "message": "Value passed rule A"}


@app.get("/exceptions/b/{resource_id}")
def trigger_custom_exception_b(resource_id: int) -> dict[str, str]:
    if resource_id not in known_resources:
        raise CustomExceptionB(f"Resource with id={resource_id} was not found")
    return {"status": "ok", "resource": known_resources[resource_id]}


@app.post("/validate-user")
def validate_user_payload(user: ValidatedUser) -> dict[str, str]:
    return {"status": "ok", "message": f"User {user.username} is valid"}


@app.post("/users", response_model=UserOut, status_code=201)
def create_user(user: UserIn) -> UserOut:
    user_id = next_user_id()
    users_db[user_id] = user.model_dump()
    return UserOut(id=user_id, **users_db[user_id])


@app.get("/users/{user_id}", response_model=UserOut)
def get_user(user_id: int) -> UserOut:
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    return UserOut(id=user_id, **users_db[user_id])


@app.delete("/users/{user_id}", status_code=204)
def delete_user(user_id: int) -> Response:
    if users_db.pop(user_id, None) is None:
        raise HTTPException(status_code=404, detail="User not found")
    return Response(status_code=204)
