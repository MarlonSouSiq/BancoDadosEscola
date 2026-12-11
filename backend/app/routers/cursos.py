from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.core.audit import register_audit
from app.core.database import get_db
from app.core.security import require_permission
from app.models.academic import Curso
from app.models.auth import Usuario
from app.schemas.academic import CursoCreate, CursoOut, CursoUpdate

router = APIRouter(prefix="/api/cursos", tags=["Módulo 1 - Cursos"])


@router.get("", response_model=List[CursoOut], summary="Consultar cursos")
def listar_cursos(
    status: Optional[str] = None,
    busca: Optional[str] = None,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permission("cursos", "visualizar")),
):
    q = db.query(Curso)
    if status:
        q = q.filter(Curso.status == status)
    if busca:
        termo = f"%{busca}%"
        q = q.filter((Curso.nome.ilike(termo)) | (Curso.sigla.ilike(termo)))
    return q.order_by(Curso.nome.asc()).all()


@router.get("/{curso_id}", response_model=CursoOut, summary="Detalhar curso")
def obter_curso(
    curso_id: int,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permission("cursos", "visualizar")),
):
    curso = db.query(Curso).filter(Curso.id == curso_id).first()
    if not curso:
        raise HTTPException(status_code=404, detail="Curso não encontrado.")
    return curso


@router.post("", response_model=CursoOut, status_code=201, summary="Cadastrar curso")
def criar_curso(
    payload: CursoCreate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permission("cursos", "criar")),
):
    sigla_upper = payload.sigla.strip().upper()
    if db.query(Curso).filter(Curso.sigla == sigla_upper).first():
        raise HTTPException(status_code=400, detail="Já existe um curso com esta sigla.")
    data = payload.model_dump()
    data["sigla"] = sigla_upper
    curso = Curso(**data)
    db.add(curso)
    db.commit()
    db.refresh(curso)
    register_audit(
        db, usuario=current_user, modulo="cursos", acao="criar",
        entidade="Curso", entidade_id=curso.id, detalhes={"sigla": curso.sigla}, request=request
    )
    return curso


@router.put("/{curso_id}", response_model=CursoOut, summary="Editar curso")
def atualizar_curso(
    curso_id: int,
    payload: CursoUpdate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permission("cursos", "editar")),
):
    curso = db.query(Curso).filter(Curso.id == curso_id).first()
    if not curso:
        raise HTTPException(status_code=404, detail="Curso não encontrado.")
    updates = payload.model_dump(exclude_unset=True)
    if "sigla" in updates and updates["sigla"]:
        updates["sigla"] = updates["sigla"].strip().upper()
        existing = db.query(Curso).filter(Curso.sigla == updates["sigla"], Curso.id != curso_id).first()
        if existing:
            raise HTTPException(status_code=400, detail="Já existe outro curso com esta sigla.")
    for k, v in updates.items():
        setattr(curso, k, v)
    db.commit()
    db.refresh(curso)
    register_audit(
        db, usuario=current_user, modulo="cursos", acao="editar",
        entidade="Curso", entidade_id=curso.id, detalhes=updates, request=request
    )
    return curso


@router.delete("/{curso_id}", summary="Excluir curso")
def excluir_curso(
    curso_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permission("cursos", "excluir")),
):
    curso = db.query(Curso).filter(Curso.id == curso_id).first()
    if not curso:
        raise HTTPException(status_code=404, detail="Curso não encontrado.")
    if curso.turmas:
        raise HTTPException(status_code=400, detail="Não é possível excluir curso com turmas vinculadas.")
    db.delete(curso)
    db.commit()
    register_audit(
        db, usuario=current_user, modulo="cursos", acao="excluir",
        entidade="Curso", entidade_id=curso_id, request=request
    )
    return {"mensagem": "Curso excluído com sucesso."}
