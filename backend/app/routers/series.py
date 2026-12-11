from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session, joinedload

from app.core.audit import register_audit
from app.core.database import get_db
from app.core.security import require_permission
from app.models.academic import Curso, Serie
from app.models.auth import Usuario
from app.schemas.academic import SerieCreate, SerieOut, SerieUpdate

router = APIRouter(prefix="/api/series", tags=["Módulo 2 - Séries"])


def _serialize_serie(s: Serie) -> SerieOut:
    return SerieOut(
        id=s.id,
        curso_id=s.curso_id,
        nome=s.nome,
        ordem=s.ordem,
        curso_nome=s.curso.nome if s.curso else None,
        curso_sigla=s.curso.sigla if s.curso else None,
    )


@router.get("", response_model=List[SerieOut], summary="Listar séries")
def listar_series(
    curso_id: Optional[int] = None,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permission("series", "visualizar")),
):
    q = db.query(Serie).options(joinedload(Serie.curso))
    if curso_id:
        q = q.filter(Serie.curso_id == curso_id)
    series = q.order_by(Serie.curso_id.asc(), Serie.ordem.asc()).all()
    return [_serialize_serie(s) for s in series]


@router.post("", response_model=SerieOut, status_code=201, summary="Cadastrar série")
def criar_serie(
    payload: SerieCreate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permission("series", "criar")),
):
    if not db.query(Curso).filter(Curso.id == payload.curso_id).first():
        raise HTTPException(status_code=404, detail="Curso não encontrado.")
    dup = (
        db.query(Serie)
        .filter(Serie.curso_id == payload.curso_id, (Serie.ordem == payload.ordem) | (Serie.nome == payload.nome))
        .first()
    )
    if dup:
        raise HTTPException(status_code=400, detail="Já existe uma série com esta ordem ou nome neste curso.")

    serie = Serie(**payload.model_dump())
    db.add(serie)
    db.commit()
    db.refresh(serie)
    serie = db.query(Serie).options(joinedload(Serie.curso)).filter(Serie.id == serie.id).first()
    register_audit(
        db, usuario=current_user, modulo="series", acao="criar",
        entidade="Serie", entidade_id=serie.id, request=request
    )
    return _serialize_serie(serie)


@router.put("/{serie_id}", response_model=SerieOut, summary="Editar série")
def atualizar_serie(
    serie_id: int,
    payload: SerieUpdate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permission("series", "editar")),
):
    serie = db.query(Serie).filter(Serie.id == serie_id).first()
    if not serie:
        raise HTTPException(status_code=404, detail="Série não encontrada.")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(serie, k, v)
    db.commit()
    serie = db.query(Serie).options(joinedload(Serie.curso)).filter(Serie.id == serie_id).first()
    register_audit(
        db, usuario=current_user, modulo="series", acao="editar",
        entidade="Serie", entidade_id=serie_id, request=request
    )
    return _serialize_serie(serie)


@router.delete("/{serie_id}", summary="Excluir série")
def excluir_serie(
    serie_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permission("series", "excluir")),
):
    serie = db.query(Serie).filter(Serie.id == serie_id).first()
    if not serie:
        raise HTTPException(status_code=404, detail="Série não encontrada.")
    if serie.turmas:
        raise HTTPException(status_code=400, detail="Não é possível excluir série com turmas vinculadas.")
    db.delete(serie)
    db.commit()
    register_audit(
        db, usuario=current_user, modulo="series", acao="excluir",
        entidade="Serie", entidade_id=serie_id, request=request
    )
    return {"mensagem": "Série excluída com sucesso."}
