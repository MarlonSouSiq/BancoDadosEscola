from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session, joinedload

from app.core.audit import register_audit
from app.core.database import get_db
from app.core.security import require_permission
from app.models.academic import Curso, Disciplina, Serie
from app.models.auth import Usuario
from app.schemas.academic import DisciplinaCreate, DisciplinaOut, DisciplinaUpdate

router = APIRouter(prefix="/api/disciplinas", tags=["Módulo 6 - Disciplinas"])


def _serialize_disciplina(d: Disciplina) -> DisciplinaOut:
    return DisciplinaOut(
        id=d.id,
        curso_id=d.curso_id,
        serie_id=d.serie_id,
        nome=d.nome,
        sigla=d.sigla,
        carga_horaria=d.carga_horaria,
        tipo=d.tipo,
        status=d.status,
        curso_nome=d.curso.nome if d.curso else None,
        serie_nome=d.serie.nome if d.serie else None,
    )


@router.get("", response_model=List[DisciplinaOut], summary="Listar disciplinas")
def listar_disciplinas(
    curso_id: Optional[int] = None,
    serie_id: Optional[int] = None,
    status: Optional[str] = None,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permission("disciplinas", "visualizar")),
):
    q = db.query(Disciplina).options(joinedload(Disciplina.curso), joinedload(Disciplina.serie))
    if curso_id:
        q = q.filter(Disciplina.curso_id == curso_id)
    if serie_id:
        q = q.filter(Disciplina.serie_id == serie_id)
    if status:
        q = q.filter(Disciplina.status == status)
    itens = q.order_by(Disciplina.curso_id.asc(), Disciplina.serie_id.asc(), Disciplina.nome.asc()).all()
    return [_serialize_disciplina(d) for d in itens]


@router.post("", response_model=DisciplinaOut, status_code=201, summary="Cadastrar disciplina")
def criar_disciplina(
    payload: DisciplinaCreate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permission("disciplinas", "criar")),
):
    if not db.query(Curso).filter(Curso.id == payload.curso_id).first():
        raise HTTPException(status_code=404, detail="Curso não encontrado.")
    if not db.query(Serie).filter(Serie.id == payload.serie_id, Serie.curso_id == payload.curso_id).first():
        raise HTTPException(status_code=404, detail="Série inválida para o curso informado.")

    sigla_upper = payload.sigla.strip().upper()
    dup = (
        db.query(Disciplina)
        .filter(
            Disciplina.curso_id == payload.curso_id,
            Disciplina.serie_id == payload.serie_id,
            Disciplina.sigla == sigla_upper,
        )
        .first()
    )
    if dup:
        raise HTTPException(status_code=400, detail="Já existe disciplina com esta sigla neste curso e série.")

    data = payload.model_dump()
    data["sigla"] = sigla_upper
    disc = Disciplina(**data)
    db.add(disc)
    db.commit()
    disc = db.query(Disciplina).options(joinedload(Disciplina.curso), joinedload(Disciplina.serie)).filter(Disciplina.id == disc.id).first()
    register_audit(
        db, usuario=current_user, modulo="disciplinas", acao="criar",
        entidade="Disciplina", entidade_id=disc.id, request=request
    )
    return _serialize_disciplina(disc)


@router.put("/{disciplina_id}", response_model=DisciplinaOut, summary="Editar disciplina")
def atualizar_disciplina(
    disciplina_id: int,
    payload: DisciplinaUpdate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permission("disciplinas", "editar")),
):
    disc = db.query(Disciplina).filter(Disciplina.id == disciplina_id).first()
    if not disc:
        raise HTTPException(status_code=404, detail="Disciplina não encontrada.")
    updates = payload.model_dump(exclude_unset=True)
    if "sigla" in updates and updates["sigla"]:
        updates["sigla"] = updates["sigla"].strip().upper()
    for k, v in updates.items():
        setattr(disc, k, v)
    db.commit()
    disc = db.query(Disciplina).options(joinedload(Disciplina.curso), joinedload(Disciplina.serie)).filter(Disciplina.id == disciplina_id).first()
    register_audit(
        db, usuario=current_user, modulo="disciplinas", acao="editar",
        entidade="Disciplina", entidade_id=disciplina_id, request=request
    )
    return _serialize_disciplina(disc)


@router.delete("/{disciplina_id}", summary="Excluir disciplina")
def excluir_disciplina(
    disciplina_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permission("disciplinas", "excluir")),
):
    disc = db.query(Disciplina).filter(Disciplina.id == disciplina_id).first()
    if not disc:
        raise HTTPException(status_code=404, detail="Disciplina não encontrada.")
    db.delete(disc)
    db.commit()
    register_audit(
        db, usuario=current_user, modulo="disciplinas", acao="excluir",
        entidade="Disciplina", entidade_id=disciplina_id, request=request
    )
    return {"mensagem": "Disciplina excluída com sucesso."}
