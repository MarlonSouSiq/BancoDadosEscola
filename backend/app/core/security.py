from datetime import datetime, timedelta, timezone
from typing import Callable, Optional

import bcrypt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from sqlalchemy.orm import Session, joinedload

from app.core.config import settings
from app.core.database import get_db

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


def hash_password(password: str) -> str:
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode("utf-8"), salt).decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        return bcrypt.checkpw(
            plain_password.encode("utf-8"),
            hashed_password.encode("utf-8"),
        )
    except Exception:
        return False


def create_access_token(subject: str, extra: Optional[dict] = None, expires_minutes: Optional[int] = None) -> str:
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=expires_minutes or settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )
    payload = {"sub": str(subject), "exp": expire}
    if extra:
        payload.update(extra)
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
):
    from app.models.auth import Perfil, PerfilPermissao, Usuario

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Token de autenticação inválido ou expirado.",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    user = (
        db.query(Usuario)
        .options(
            joinedload(Usuario.perfil)
            .joinedload(Perfil.permissoes_associadas)
            .joinedload(PerfilPermissao.permissao)
        )
        .filter(Usuario.id == int(user_id))
        .first()
    )
    if not user or not user.ativo:
        raise credentials_exception
    return user


def user_has_permission(user, modulo: str, acao: str) -> bool:
    if not user or not user.perfil:
        return False
    if user.perfil.nome == "Administrador":
        return True
    for assoc in user.perfil.permissoes_associadas:
        if assoc.permitido and assoc.permissao.modulo == modulo and assoc.permissao.acao == acao:
            return True
    return False


def require_permission(modulo: str, acao: str) -> Callable:
    def dependency(current_user=Depends(get_current_user)):
        if not user_has_permission(current_user, modulo, acao):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Acesso negado: perfil '{current_user.perfil.nome}' não possui permissão '{modulo}:{acao}'.",
            )
        return current_user

    return dependency
