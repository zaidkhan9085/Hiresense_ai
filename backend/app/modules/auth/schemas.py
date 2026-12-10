"""Request/response shapes for register, login and refresh."""

from typing import Annotated, Literal

from pydantic import BaseModel, EmailStr, Field, StringConstraints

# Passwords are NEVER stripped or changed: "  secret" and "secret" are different passwords.
Password = Annotated[str, Field(min_length=8, max_length=128)]
FullName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=150)]


class RegisterRequest(BaseModel):
    email: EmailStr  # checks the format (needs the email-validator package)
    password: Password
    full_name: FullName
    # No `role` field on purpose: a client can't make itself admin. Admins change roles later.


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)  # old passwords may predate new rules


class RefreshRequest(BaseModel):
    refresh_token: str = Field(min_length=1)


class AccessToken(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"


class TokenPair(AccessToken):
    refresh_token: str
