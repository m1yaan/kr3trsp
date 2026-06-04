import secrets

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials

from memory_users import http_basic
from settings import cfg

docs_basic = HTTPBasic()


def require_task61_user(credentials: HTTPBasicCredentials = Depends(http_basic)) -> str:
    ok_user = secrets.compare_digest(credentials.username, cfg.basic_login_user)
    ok_pass = secrets.compare_digest(credentials.password, cfg.basic_login_password)
    if not (ok_user and ok_pass):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Basic"},
        )
    return credentials.username


def guard_docs(credentials: HTTPBasicCredentials = Depends(docs_basic)) -> None:
    ok_user = secrets.compare_digest(credentials.username, cfg.docs_user)
    ok_pass = secrets.compare_digest(credentials.password, cfg.docs_password)
    if not (ok_user and ok_pass):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid documentation credentials",
            headers={"WWW-Authenticate": "Basic"},
        )
