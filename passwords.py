from passlib.context import CryptContext

bcrypt_ctx = CryptContext(schemes=["bcrypt"], deprecated="auto")


def make_hash(plain: str) -> str:
    return bcrypt_ctx.hash(plain)


def check_hash(plain: str, hashed: str) -> bool:
    return bcrypt_ctx.verify(plain, hashed)
