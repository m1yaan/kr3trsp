import random
import secrets
from datetime import UTC, datetime, timedelta
from typing import Any

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from settings import cfg

bearer_scheme = HTTPBearer(auto_error=False)


def build_token(subject: str, **extra: Any) -> str:
    expires = datetime.now(UTC) + timedelta(minutes=cfg.jwt_ttl_minutes)
    payload: dict[str, Any] = {"sub": subject, "exp": expires, **extra}
    return jwt.encode(payload, cfg.jwt_secret, algorithm=cfg.jwt_algorithm)


def parse_token(token: str) -> dict[str, Any]:
    return jwt.decode(token, cfg.jwt_secret, algorithms=[cfg.jwt_algorithm])


def stub_authenticate(username: str, password: str) -> bool:
    """Задание 6.4: упрощённая проверка (демо)."""
    _ = (username, password)
    return random.choice([True, False])


def current_jwt_payload(
    creds: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> dict[str, Any]:
    if creds is None or creds.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )
    try:
        return parse_token(creds.credentials)
    except jwt.ExpiredSignatureError as err:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token expired",
            headers={"WWW-Authenticate": "Bearer"},
        ) from err
    except jwt.PyJWTError as err:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
            headers={"WWW-Authenticate": "Bearer"},
        ) from err
