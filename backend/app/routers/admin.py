from pathlib import Path
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.core.audit import register_audit
from app.core.config import settings
from app.core.database import get_db
from app.core.security import require_permission
from app.models.auth import Usuario
from app.models.system import AuditLog, BackupRegistro, ConfiguracaoSistema
from app.schemas.system import (
    AuditLogOut,
    BackupRegistroOut,
    ConfiguracaoOut,
    ConfiguracaoUpdateItem,
)
from app.services.backup_service import executar_backup

router = APIRouter(prefix="/api/admin", tags=["Administração - Auditoria, Backups e Configurações"])


@router.get("/auditoria", response_model=List[AuditLogOut], summary="Consultar logs de auditoria")
def listar_auditoria(
    modulo: Optional[str] = None,
    limit: int = 100,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permission("auditoria", "visualizar")),
):
    q = db.query(AuditLog)
    if modulo:
        q = q.filter(AuditLog.modulo == modulo)
    return q.order_by(AuditLog.created_at.desc()).limit(min(limit, 500)).all()


@router.get("/backups", response_model=List[BackupRegistroOut], summary="Listar backups realizados")
def listar_backups(
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permission("backups", "gerenciar")),
):
    return db.query(BackupRegistro).order_by(BackupRegistro.created_at.desc()).all()


@router.post("/backups/executar", response_model=BackupRegistroOut, summary="Executar backup manual agora")
def criar_backup_manual(
    request: Request,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permission("backups", "gerenciar")),
):
    reg = executar_backup(db, tipo="Manual", usuario_id=current_user.id)
    register_audit(
        db, usuario=current_user, modulo="backups", acao="executar_manual",
        entidade="BackupRegistro", entidade_id=reg.id,
        detalhes={"arquivo": reg.nome_arquivo, "status": reg.status}, request=request
    )
    return reg


@router.get("/backups/{backup_id}/download", summary="Baixar arquivo de backup")
def download_backup(
    backup_id: int,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permission("backups", "gerenciar")),
):
    reg = db.query(BackupRegistro).filter(BackupRegistro.id == backup_id).first()
    if not reg:
        raise HTTPException(status_code=404, detail="Backup não encontrado.")
    path = Path(reg.caminho_arquivo)
    if not path.exists():
        raise HTTPException(status_code=404, detail="Arquivo de backup não encontrado no disco.")
    return FileResponse(path=path, filename=reg.nome_arquivo, media_type="application/zip")


@router.get("/configuracoes", response_model=List[ConfiguracaoOut], summary="Listar configurações do sistema")
def listar_configuracoes(
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permission("configuracoes", "gerenciar")),
):
    return db.query(ConfiguracaoSistema).order_by(ConfiguracaoSistema.chave.asc()).all()


@router.put("/configuracoes", response_model=List[ConfiguracaoOut], summary="Atualizar configurações do sistema")
def atualizar_configuracoes(
    itens: List[ConfiguracaoUpdateItem],
    request: Request,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permission("configuracoes", "gerenciar")),
):
    for item in itens:
        cfg = db.query(ConfiguracaoSistema).filter(ConfiguracaoSistema.chave == item.chave).first()
        if cfg:
            cfg.valor = item.valor
        else:
            db.add(ConfiguracaoSistema(chave=item.chave, valor=item.valor))
    db.commit()
    register_audit(
        db, usuario=current_user, modulo="configuracoes", acao="atualizar",
        detalhes={"chaves": [i.chave for i in itens]}, request=request
    )
    return db.query(ConfiguracaoSistema).order_by(ConfiguracaoSistema.chave.asc()).all()


@router.get("/status-ambiente", summary="Status da conexão de banco, diretórios locais e Supabase")
def status_ambiente(
    _: Usuario = Depends(require_permission("configuracoes", "gerenciar")),
):
    return {
        "ambiente": settings.ENVIRONMENT,
        "banco": "SQLite Local (Fallback)" if settings.USE_SQLITE_FALLBACK else "PostgreSQL / Supabase",
        "supabase_storage_integrado": settings.supabase_enabled,
        "diretorios": {
            "base": str(settings.base_path),
            "uploads": str(settings.uploads_dir),
            "relatorios": str(settings.relatorios_dir),
            "backups": str(settings.backups_dir),
            "logs": str(settings.logs_dir),
            "database": str(settings.database_dir),
            "documentacao": str(settings.documentacao_dir),
        },
    }
