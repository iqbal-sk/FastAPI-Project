from typing import Any, Dict

try:
    from passlib.context import CryptContext  # type: ignore
except Exception:  # pragma: no cover - optional dependency fallback
    CryptContext = None  # type: ignore


if CryptContext is not None:
    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

    def get_password_hash(password: str) -> str:
        return pwd_context.hash(password)

    def verify_password(plain_password: str, hashed_password: str) -> bool:
        return pwd_context.verify(plain_password, hashed_password)
else:
    # Fallback hashing using sha256 with per-hash salt so tests can run without passlib
    import hashlib
    import secrets

    def get_password_hash(password: str) -> str:
        salt = secrets.token_hex(16)
        digest = hashlib.sha256((salt + password).encode()).hexdigest()
        return f"sha256${salt}${digest}"

    def verify_password(plain_password: str, hashed_password: str) -> bool:
        try:
            _alg, salt, digest = hashed_password.split("$", 2)
        except ValueError:
            return False
        check = hashlib.sha256((salt + plain_password).encode()).hexdigest()
        return check == digest


def create_access_token(data: Dict[str, Any]) -> str:
    # To be implemented with python-jose when login is built
    raise NotImplementedError


def decode_access_token(token: str) -> Dict[str, Any]:
    # To be implemented with python-jose when login is built
    raise NotImplementedError
