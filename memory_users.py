import secrets

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials

from passwords import check_hash, make_hash
from schemas import UserInDB

http_basic = HTTPBasic()
fake_users_db: dict[str, UserInDB] = {}


def lookup_memory_user(username: str) -> UserInDB | None:
    for key, record in fake_users_db.items():
        if secrets.compare_digest(key, username):
            return record
    return None


def add_memory_user(username: str, password: str) -> UserInDB:
    record = UserInDB(username=username, hashed_password=make_hash(password))
    fake_users_db[username] = record
    return record


def auth_user(credentials: HTTPBasicCredentials = Depends(http_basic)) -> UserInDB:
    user = lookup_memory_user(credentials.username)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Basic"},
        )
    if not secrets.compare_digest(user.username, credentials.username):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Basic"},
        )
    if not check_hash(credentials.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Basic"},
        )
    return user
