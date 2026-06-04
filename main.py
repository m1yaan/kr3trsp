from contextlib import asynccontextmanager
from typing import Any

from fastapi import Depends, FastAPI, HTTPException, Request, status
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.responses import JSONResponse, PlainTextResponse
from slowapi import Limiter
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from slowapi.util import get_remote_address

from basic_auth import guard_docs, require_task61_user
from jwt_auth import build_token, current_jwt_payload, stub_authenticate
from memory_users import add_memory_user, auth_user, lookup_memory_user
from rbac import items_store, need_perm, next_item_id, only_roles
from schemas import (
    AccessTokenOut,
    ItemCreate,
    ItemOut,
    ItemPatch,
    LoginBody,
    MsgOut,
    PlainRegisterBody,
    RegisterBody,
    TodoIn,
    TodoOut,
    TodoPatch,
    User,
)
from settings import cfg
from todo_storage import add_todo, load_todo, patch_todo, remove_todo
from user_storage import (
    insert_hashed_user,
    insert_plain_user,
    username_taken,
    verify_db_login,
)

limiter = Limiter(key_func=get_remote_address)


@asynccontextmanager
async def lifespan(_: FastAPI):
    from init_db import bootstrap_db

    bootstrap_db(quiet=True)
    yield


def on_rate_limit(_: Request, __: RateLimitExceeded) -> JSONResponse:
    return JSONResponse(
        status_code=429,
        content={"detail": "Too many requests"},
    )


app = FastAPI(
    title="КР3 FastAPI — Петров",
    lifespan=lifespan,
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)
app.state.limiter = limiter
app.add_middleware(SlowAPIMiddleware)
app.add_exception_handler(RateLimitExceeded, on_rate_limit)


def mount_docs(application: FastAPI) -> None:
    if cfg.dev_mode:

        @application.get("/docs", include_in_schema=False)
        async def swagger_ui(_: None = Depends(guard_docs)):
            return get_swagger_ui_html(
                openapi_url="/openapi.json",
                title=f"{application.title} — docs",
            )

        @application.get("/openapi.json", include_in_schema=False)
        async def openapi_json(_: None = Depends(guard_docs)):
            return JSONResponse(application.openapi())

        @application.get("/redoc", include_in_schema=False)
        async def redoc_hidden():
            raise HTTPException(status_code=404)

    else:

        @application.get("/docs", include_in_schema=False)
        @application.get("/openapi.json", include_in_schema=False)
        @application.get("/redoc", include_in_schema=False)
        async def docs_disabled():
            raise HTTPException(status_code=404)


mount_docs(app)


# --- 6.1 ---
@app.get("/basic/login", tags=["6.1"])
def lesson61_login(_: str = Depends(require_task61_user)) -> PlainTextResponse:
    return PlainTextResponse("You got my secret, welcome")


# --- 6.2 ---
@app.post("/memory/register", tags=["6.2"])
def lesson62_register(body: User) -> MsgOut:
    if lookup_memory_user(body.username):
        raise HTTPException(status_code=400, detail="User already exists")
    add_memory_user(body.username, body.password)
    return MsgOut(message=f"User '{body.username}' added to memory store")


@app.get("/memory/login", tags=["6.2"])
def lesson62_login(user=Depends(auth_user)) -> MsgOut:
    return MsgOut(message=f"Welcome, {user.username}!")


# --- 6.4 (демо JWT) ---
@app.post("/legacy/login", response_model=AccessTokenOut, tags=["6.4"])
def lesson64_login(body: LoginBody) -> AccessTokenOut:
    if not stub_authenticate(body.username, body.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = build_token(body.username)
    return AccessTokenOut(access_token=token)


@app.get("/legacy/protected", tags=["6.4"])
def lesson64_protected(payload: dict = Depends(current_jwt_payload)) -> MsgOut:
    return MsgOut(message=f"Hello, {payload.get('sub', 'user')}!")


# --- 6.5 + 7.1 ---
@app.post("/register", status_code=201, tags=["6.5"])
@limiter.limit("1/minute")
def lesson65_register(request: Request, body: RegisterBody) -> MsgOut:
    if username_taken(body.username):
        raise HTTPException(status_code=409, detail="User already exists")
    insert_hashed_user(body.username, body.password, body.role)
    return MsgOut(message="New user created")


@app.post("/login", response_model=AccessTokenOut, tags=["6.5"])
@limiter.limit("5/minute")
def lesson65_login(request: Request, body: LoginBody) -> AccessTokenOut:
    if not username_taken(body.username):
        raise HTTPException(status_code=404, detail="User not found")
    verified = verify_db_login(body.username, body.password)
    if verified is None:
        raise HTTPException(status_code=401, detail="Authorization failed")
    name, role = verified
    token = build_token(name, role=role)
    return AccessTokenOut(access_token=token)


@app.get("/protected_resource", tags=["6.5", "7.1"])
def lesson65_protected(
    _: dict = Depends(current_jwt_payload),
    __: str = Depends(only_roles("admin", "user")),
) -> MsgOut:
    return MsgOut(message="Access granted")


# --- 8.1 ---
@app.post("/sqlite/register", tags=["8.1"])
def lesson81_register(body: PlainRegisterBody) -> MsgOut:
    if username_taken(body.username):
        raise HTTPException(status_code=409, detail="User already exists")
    try:
        insert_plain_user(body.username, body.password)
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Database error") from exc
    return MsgOut(message="User registered successfully!")


# --- 7.1 RBAC ---
@app.post("/items", response_model=ItemOut, tags=["7.1"])
def rbac_create(item: ItemCreate, _: str = Depends(need_perm("create"))) -> ItemOut:
    item_id = next_item_id()
    items_store[item_id] = {"id": item_id, "name": item.name, "note": item.note}
    return ItemOut(**items_store[item_id])


@app.get("/items/{item_id}", response_model=ItemOut, tags=["7.1"])
def rbac_read(item_id: int, _: str = Depends(need_perm("read"))) -> ItemOut:
    if item_id not in items_store:
        raise HTTPException(status_code=404, detail="Item not found")
    return ItemOut(**items_store[item_id])


@app.put("/items/{item_id}", response_model=ItemOut, tags=["7.1"])
def rbac_update(
    item_id: int,
    patch: ItemPatch,
    _: str = Depends(need_perm("update")),
) -> ItemOut:
    if item_id not in items_store:
        raise HTTPException(status_code=404, detail="Item not found")
    stored = items_store[item_id]
    if patch.name is not None:
        stored["name"] = patch.name
    if patch.note is not None:
        stored["note"] = patch.note
    return ItemOut(**stored)


@app.delete("/items/{item_id}", tags=["7.1"])
def rbac_delete(item_id: int, _: str = Depends(need_perm("delete"))) -> MsgOut:
    if item_id not in items_store:
        raise HTTPException(status_code=404, detail="Item not found")
    del items_store[item_id]
    return MsgOut(message="Item deleted")


@app.get("/guest/items", tags=["7.1"])
def rbac_guest_list(role: str = Depends(only_roles("admin", "user", "guest"))) -> dict[str, Any]:
    return {
        "role": role,
        "items": [ItemOut(**x) for x in items_store.values()],
    }


# --- 8.2 Todo ---
@app.post("/todos", response_model=TodoOut, status_code=201, tags=["8.2"])
def todo_create(data: TodoIn) -> TodoOut:
    return TodoOut(**add_todo(data.title, data.description))


@app.get("/todos/{todo_id}", response_model=TodoOut, tags=["8.2"])
def todo_read(todo_id: int) -> TodoOut:
    row = load_todo(todo_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Todo not found")
    return TodoOut(**row)


@app.put("/todos/{todo_id}", response_model=TodoOut, tags=["8.2"])
def todo_update(todo_id: int, data: TodoPatch) -> TodoOut:
    row = patch_todo(todo_id, data.title, data.description, data.completed)
    if row is None:
        raise HTTPException(status_code=404, detail="Todo not found")
    return TodoOut(**row)


@app.delete("/todos/{todo_id}", tags=["8.2"])
def todo_delete(todo_id: int) -> MsgOut:
    if not remove_todo(todo_id):
        raise HTTPException(status_code=404, detail="Todo not found")
    return MsgOut(message="Todo deleted successfully")


@app.get("/health", tags=["service"])
def health() -> dict[str, str]:
    return {"status": "ok", "mode": cfg.mode}
