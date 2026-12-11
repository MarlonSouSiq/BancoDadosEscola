import json
import logging
from logging.handlers import RotatingFileHandler
from typing import Any, Optional

from fastapi import Request
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.system import AuditLog

_logger = logging.getLogger("escola.audit")
_logger.setLevel(logging.INFO)
if not _logger.handlers:
    settings.ensure_directories()
    handler = RotatingFileHandler(
        settings.logs_dir / "audit.log",
        maxBytes=5 * 1024 * 1024,
        backupCount=10,
        encoding="utf-8",
    )
    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
    handler.setFormatter(formatter)
    _logger.addHandler(handler)


def register_audit(
    db: Session,
    *,
    usuario: Any = None,
    modulo: str,
    acao: str,
    entidade: Optional[str] = None,
    entidade_id: Optional[Any] = None,
    detalhes: Optional[dict] = None,
    request: Optional[Request] = None,
) -> None:
    ip_address = request.client.host if request and request.client else None
    usuario_id = getattr(usuario, "id", None)
    usuario_nome = getattr(usuario, "nome", None) or "Sistema"

    log_row = AuditLog(
        usuario_id=usuario_id,
        usuario_nome=usuario_nome,
        modulo=modulo,
        acao=acao,
        entidade=entidade,
        entidade_id=str(entidade_id) if entidade_id is not None else None,
        detalhes=detalhes or {},
        ip_address=ip_address,
    )
    db.add(log_row)
    db.commit()

    _logger.info(
        json.dumps(
            {
                "usuario_id": usuario_id,
                "usuario_nome": usuario_nome,
                "modulo": modulo,
                "acao": acao,
                "entidade": entidade,
                "entidade_id": str(entidade_id) if entidade_id is not None else None,
                "detalhes": detalhes or {},
                "ip": ip_address,
            },
            ensure_ascii=False,
        )
    )
