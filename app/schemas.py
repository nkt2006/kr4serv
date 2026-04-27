from pydantic import BaseModel, EmailStr, conint, constr


class UserIn(BaseModel):
    username: str
    age: int


class UserOut(UserIn):
    id: int


class ValidatedUser(BaseModel):
    username: str
    age: conint(gt=18)
    email: EmailStr
    password: constr(min_length=8, max_length=16)
    phone: str | None = "Unknown"


class ErrorResponse(BaseModel):
    error: str
    code: int


class ValidationErrorDetail(BaseModel):
    field: str
    message: str
    error_type: str


class ValidationErrorResponse(ErrorResponse):
    details: list[ValidationErrorDetail]
