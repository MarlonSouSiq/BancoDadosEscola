from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.core.audit import register_audit
from app.core.database import get_db
from app.core.security import hash_password, require_permission
from app.models.academic import Professor
from app.models.auth import Perfil, Usuario
from app.schemas.academic import ProfessorCreate, ProfessorOut, ProfessorUpdate

router = APIRouter(prefix="/api/professores", tags=["Módulo 8 - Professores"])


@router.get("", response_model=List[ProfessorOut], summary="Listar professores")
def listar_professores(
    busca: Optional[str] = None,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permission("professores", "visualizar")),
):
    q = db.query(Professor)
    if busca:
        termo = f"%{busca}%"
        q = q.filter((Professor.nome.ilike(termo)) | (Professor.especialidade.ilike(termo)))
    return q.order_by(Professor.nome.asc()).all()


@router.post("", response_model=ProfessorOut, status_code=201, summary="Cadastrar professor")
def criar_professor(
    payload: ProfessorCreate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permission("professores", "criar")),
):
    if db.query(Professor).filter((Professor.cpf == payload.cpf) | (Professor.email == payload.email)).first():
        raise HTTPException(status_code=400, detail="Já existe professor com este CPF ou e-mail.")

    usuario_id = None
    if payload.criar_usuario:
        perfil_prof = db.query(Perfil).filter(Perfil.nome == "Professor").first()
        if perfil_prof and not db.query(Usuario).filter(Usuario.email == payload.email).first():
            username = payload.email.split("@")[0]
            if db.query(Usuario).filter(Usuario.username == username).first():
                username = f"{username}_{payload.cpf[:3]}"
            user = Usuario(
                nome=payload.nome,
                email=payload.email,
                username=username,
                senha_hash=hash_password(payload.senha_inicial or "prof123"),
                perfil_id=perfil_prof.id,
                ativo=True,
            )
            db.add(user)
            db.flush()
            usuario_id = user.id

    prof = Professor(
        nome=payload.nome,
        cpf=payload.cpf,
        formacao=payload.formacao,
        telefone=payload.telefone,
        email=payload.email,
        especialidade=payload.especialidade,
        ativo=payload.ativo,
        usuario_id=usuario_id,
    )
    db.add(prof)
    db.commit()
    db.refresh(prof)
    register_audit(
        db, usuario=current_user, modulo="professores", acao="criar",
        entidade="Professor", entidade_id=prof.id, request=request
    )
    return prof


@router.put("/{professor_id}", response_model=ProfessorOut, summary="Editar professor")
def atualizar_professor(
    professor_id: int,
    payload: ProfessorUpdate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permission("professores", "editar")),
):
    prof = db.query(Professor).filter(Professor.id == professor_id).first()
    if not prof:
        raise HTTPException(status_code=404, detail="Professor não encontrado.")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(prof, k, v)
    db.commit()
    db.refresh(prof)
    register_audit(
        db, usuario=current_user, modulo="professores", acao="editar",
        entidade="Professor", entidade_id=professor_id, request=request
    )
    return prof


@router.delete("/{professor_id}", summary="Excluir professor")
def excluir_professor(
    professor_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permission("professores", "excluir")),
):
    prof = db.query(Professor).filter(Professor.id == professor_id).first()
    if not prof:
        raise HTTPException(status_code=404, detail="Professor não encontrado.")
    db.delete(prof)
    db.commit()
    register_audit(
        db, usuario=current_user, modulo="professores", acao="excluir",
        entidade="Professor", entidade_id=professor_id, request=request
    )
    return {"mensagem": "Professor excluído com sucesso."}
