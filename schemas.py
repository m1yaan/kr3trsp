from typing import Literal

from pydantic import BaseModel


class UserBase(BaseModel):
    username: str


class User(UserBase):
    password: str


class UserInDB(UserBase):
    hashed_password: str


class RegisterBody(UserBase):
    password: str
    role: Literal["admin", "user", "guest"] = "user"


class LoginBody(UserBase):
    password: str


class PlainRegisterBody(UserBase):
    password: str


class AccessTokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"


class MsgOut(BaseModel):
    message: str


class TodoIn(BaseModel):
    title: str
    description: str


class TodoPatch(BaseModel):
    title: str
    description: str
    completed: bool


class TodoOut(BaseModel):
    id: int
    title: str
    description: str
    completed: bool = False


class ItemCreate(BaseModel):
    name: str
    note: str = ""


class ItemPatch(BaseModel):
    name: str | None = None
    note: str | None = None


class ItemOut(BaseModel):
    id: int
    name: str
    note: str = ""
