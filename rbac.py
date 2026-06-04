from collections.abc import Callable
from typing import Any

from fastapi import Depends, HTTPException, status

from jwt_auth import current_jwt_payload

PERMS: dict[str, set[str]] = {
    "admin": {"create", "read", "update", "delete"},
    "user": {"read", "update"},
    "guest": {"read"},
}

items_store: dict[int, dict[str, Any]] = {}
_items_seq = 1


def next_item_id() -> int:
    global _items_seq
    value = _items_seq
    _items_seq += 1
    return value


def role_from_token(payload: dict = Depends(current_jwt_payload)) -> str:
    role = payload.get("role")
    if not role:
        raise HTTPException(status_code=401, detail="Role missing in token")
    return str(role)


def only_roles(*roles: str) -> Callable:
    def _dep(current_role: str = Depends(role_from_token)) -> str:
        if current_role not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role '{current_role}' has no access",
            )
        return current_role

    return _dep


def need_perm(action: str) -> Callable:
    def _dep(current_role: str = Depends(role_from_token)) -> str:
        if action not in PERMS.get(current_role, set()):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Action '{action}' denied for '{current_role}'",
            )
        return current_role

    return _dep
