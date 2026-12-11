from datetime import date
from decimal import Decimal
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session, joinedload

from app.core.audit import register_audit
from app.core.database import get_db
from app.core.security import require_permission
from app.models.academic import Turma
from app.models.auth import Usuario
from app.models.financial import Mensalidade
from app.models.student import Aluno, Matricula
from app.schemas.student import (
    MatriculaCreate,
    MatriculaOut,
    MatriculaRematricula,
    MatriculaStatusChange,
)

router = APIRouter(prefix="/api/matriculas", tags=["Módulo 5 - Matrículas e Histórico Escolar"])


def _serialize_matricula(m: Matricula) -> MatriculaOut:
    return MatriculaOut(
        id=m.id,
        aluno_id=m.aluno_id,
        aluno_nome=m.aluno.nome_completo if m.aluno else None,
        aluno_matricula=m.aluno.matricula if m.aluno else None,
        curso_id=m.curso_id,
        curso_nome=m.curso.nome if m.curso else None,
        serie_id=m.serie_id,
        serie_nome=m.serie.nome if m.serie else None,
        serie_ordem=m.serie.ordem if m.serie else None,
        turma_id=m.turma_id,
        turma_nome=m.turma.nome if m.turma else None,
        ano_letivo=m.ano_letivo,
        data_matricula=m.data_matricula,
        status=m.status,
        situacao_final=m.situacao_final,
        observacoes=m.observacoes,
        created_at=m.created_at,
    )


@router.get("", response_model=List[MatriculaOut], summary="Consultar matrículas / histórico escolar")
def listar_matriculas(
    aluno_id: Optional[int] = None,
    turma_id: Optional[int] = None,
    ano_letivo: Optional[int] = None,
    status: Optional[str] = None,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permission("matriculas", "visualizar")),
):
    q = db.query(Matricula).options(
        joinedload(Matricula.aluno),
        joinedload(Matricula.curso),
        joinedload(Matricula.serie),
        joinedload(Matricula.turma),
    )
    if aluno_id:
        q = q.filter(Matricula.aluno_id == aluno_id)
    if turma_id:
        q = q.filter(Matricula.turma_id == turma_id)
    if ano_letivo:
        q = q.filter(Matricula.ano_letivo == ano_letivo)
    if status:
        q = q.filter(Matricula.status == status)
    return [_serialize_matricula(m) for m in q.order_by(Matricula.ano_letivo.desc(), Matricula.id.desc()).all()]


@router.post("", response_model=MatriculaOut, status_code=201, summary="Matricular aluno em turma")
def matricular(
    payload: MatriculaCreate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permission("matriculas", "criar")),
):
    aluno = db.query(Aluno).filter(Aluno.id == payload.aluno_id).first()
    turma = db.query(Turma).filter(Turma.id == payload.turma_id).first()
    if not aluno or not turma:
        raise HTTPException(status_code=404, detail="Aluno ou turma não encontrados.")
    if turma.status != "Aberta":
        raise HTTPException(status_code=400, detail=f"Não é possível matricular em turma com status '{turma.status}'.")

    vagas_ocupadas = (
        db.query(Matricula)
        .filter(Matricula.turma_id == turma.id, Matricula.status.in_(["Ativa", "Rematriculada"]))
        .count()
    )
    if vagas_ocupadas >= turma.max_alunos:
        raise HTTPException(status_code=400, detail="Turma atingiu a quantidade máxima de alunos.")

    dup = db.query(Matricula).filter(Matricula.aluno_id == aluno.id, Matricula.turma_id == turma.id).first()
    if dup:
        raise HTTPException(status_code=400, detail="Aluno já possui matrícula registrada nesta turma.")

    data_mat = payload.data_matricula or date.today()
    mat = Matricula(
        aluno_id=aluno.id,
        curso_id=turma.curso_id,
        serie_id=turma.serie_id,
        turma_id=turma.id,
        ano_letivo=turma.ano_letivo,
        data_matricula=data_mat,
        status="Ativa",
        situacao_final="Cursando",
        observacoes=payload.observacoes,
    )
    aluno.status = "Matriculado"
    db.add(mat)
    db.flush()

    if payload.gerar_mensalidades and payload.valor_mensalidade is not None:
        if not db.query(Mensalidade).filter(
            Mensalidade.aluno_id == aluno.id,
            Mensalidade.ano_referencia == turma.ano_letivo,
            Mensalidade.referencia == "Matrícula",
        ).first():
            db.add(
                Mensalidade(
                    aluno_id=aluno.id,
                    matricula_id=mat.id,
                    ano_referencia=turma.ano_letivo,
                    referencia="Matrícula",
                    valor=Decimal(str(payload.valor_mensalidade)),
                    vencimento=data_mat,
                    situacao="Aberto",
                )
            )

    db.commit()
    register_audit(
        db, usuario=current_user, modulo="matriculas", acao="matricular",
        entidade="Matricula", entidade_id=mat.id, detalhes={"turma": turma.nome}, request=request
    )
    return _load_matricula(db, mat.id)


@router.post("/{matricula_id}/rematricular", response_model=MatriculaOut, status_code=201, summary="Rematricular aluno em nova turma/série")
def rematricular(
    matricula_id: int,
    payload: MatriculaRematricula,
    request: Request,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permission("matriculas", "criar")),
):
    mat_anterior = db.query(Matricula).filter(Matricula.id == matricula_id).first()
    nova_turma = db.query(Turma).filter(Turma.id == payload.nova_turma_id).first()
    if not mat_anterior or not nova_turma:
        raise HTTPException(status_code=404, detail="Matrícula ou nova turma não encontrada.")
    if nova_turma.status != "Aberta":
        raise HTTPException(status_code=400, detail="Nova turma não está aberta para matrícula.")

    nova_mat = Matricula(
        aluno_id=mat_anterior.aluno_id,
        curso_id=nova_turma.curso_id,
        serie_id=nova_turma.serie_id,
        turma_id=nova_turma.id,
        ano_letivo=nova_turma.ano_letivo,
        data_matricula=date.today(),
        status="Rematriculada",
        situacao_final="Cursando",
        observacoes=payload.observacoes or f"Rematrícula originada da matrícula #{mat_anterior.id}",
    )
    db.add(nova_mat)
    aluno = db.query(Aluno).filter(Aluno.id == mat_anterior.aluno_id).first()
    if aluno:
        aluno.status = "Matriculado"
    db.commit()
    register_audit(
        db, usuario=current_user, modulo="matriculas", acao="rematricular",
        entidade="Matricula", entidade_id=nova_mat.id, request=request
    )
    return _load_matricula(db, nova_mat.id)


@router.post("/{matricula_id}/alterar-status", response_model=MatriculaOut, summary="Transferir, Trancar, Cancelar ou Reativar matrícula")
def alterar_status_matricula(
    matricula_id: int,
    payload: MatriculaStatusChange,
    request: Request,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permission("matriculas", "editar")),
):
    mat = db.query(Matricula).filter(Matricula.id == matricula_id).first()
    if not mat:
        raise HTTPException(status_code=404, detail="Matrícula não encontrada.")
    mat.status = payload.status
    if payload.observacoes:
        mat.observacoes = payload.observacoes

    aluno = db.query(Aluno).filter(Aluno.id == mat.aluno_id).first()
    if aluno:
        if payload.status == "Transferida":
            aluno.status = "Transferido"
        elif payload.status == "Trancada":
            aluno.status = "Trancado"
        elif payload.status == "Ativa":
            aluno.status = "Matriculado"

    db.commit()
    register_audit(
        db, usuario=current_user, modulo="matriculas", acao=f"status_{payload.status.lower()}",
        entidade="Matricula", entidade_id=matricula_id, request=request
    )
    return _load_matricula(db, matricula_id)


def _load_matricula(db: Session, matricula_id: int) -> MatriculaOut:
    mat = (
        db.query(Matricula)
        .options(
            joinedload(Matricula.aluno),
            joinedload(Matricula.curso),
            joinedload(Matricula.serie),
            joinedload(Matricula.turma),
        )
        .filter(Matricula.id == matricula_id)
        .first()
    )
    return _serialize_matricula(mat)
