from pydantic import BaseModel, EmailStr, Field


class RequestEmail(BaseModel):
    email: EmailStr


class RequestResetPassword(BaseModel):
    email: EmailStr


class ResetPassword(BaseModel):
    password: str = Field(..., min_length=6, max_length=128)
