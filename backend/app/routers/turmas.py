from typing import List, Literal, Optional

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session, joinedload

from app.core.audit import register_audit
from app.core.database import get_db
from app.core.security import require_permission
from app.models.academic import Curso, Disciplina, Professor, Serie, Turma, TurmaDisciplina
from app.models.auth import Usuario
from app.models.student import Aluno, Matricula
from app.schemas.academic import (
    TurmaAlunoOut,
    TurmaCreate,
    TurmaDisciplinaAssign,
    TurmaDisciplinaOut,
    TurmaOut,
    TurmaUpdate,
)
from app.services.report_service import gerar_relatorio

router = APIRouter(prefix="/api/turmas", tags=["Módulo 3 - Turmas"])


def _serialize_turma(t: Turma, db: Session) -> TurmaOut:
    total_alunos = (
        db.query(Matricula)
        .filter(Matricula.turma_id == t.id, Matricula.status.in_(["Ativa", "Rematriculada"]))
        .count()
    )
    return TurmaOut(
        id=t.id,
        curso_id=t.curso_id,
        serie_id=t.serie_id,
        ano_letivo=t.ano_letivo,
        nome=t.nome,
        turno=t.turno,
        max_alunos=t.max_alunos,
        status=t.status,
        curso_nome=t.curso.nome if t.curso else None,
        serie_nome=t.serie.nome if t.serie else None,
        total_alunos=total_alunos,
    )


@router.get("", response_model=List[TurmaOut], summary="Listar turmas")
def listar_turmas(
    curso_id: Optional[int] = None,
    serie_id: Optional[int] = None,
    ano_letivo: Optional[int] = None,
    status: Optional[str] = None,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permission("turmas", "visualizar")),
):
    q = db.query(Turma).options(joinedload(Turma.curso), joinedload(Turma.serie))
    if curso_id:
        q = q.filter(Turma.curso_id == curso_id)
    if serie_id:
        q = q.filter(Turma.serie_id == serie_id)
    if ano_letivo:
        q = q.filter(Turma.ano_letivo == ano_letivo)
    if status:
        q = q.filter(Turma.status == status)
    turmas = q.order_by(Turma.ano_letivo.desc(), Turma.nome.asc()).all()
    return [_serialize_turma(t, db) for t in turmas]


@router.post("", response_model=TurmaOut, status_code=201, summary="Abrir turma")
def abrir_turma(
    payload: TurmaCreate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permission("turmas", "criar")),
):
    curso = db.query(Curso).filter(Curso.id == payload.curso_id).first()
    serie = db.query(Serie).filter(Serie.id == payload.serie_id, Serie.curso_id == payload.curso_id).first()
    if not curso or not serie:
        raise HTTPException(status_code=404, detail="Curso ou série inválidos para abertura de turma.")

    nome_turma = payload.nome.strip().upper() if payload.nome else ""
    if not nome_turma:
        count_exist = (
            db.query(Turma)
            .filter(
                Turma.curso_id == curso.id,
                Turma.serie_id == serie.id,
                Turma.ano_letivo == payload.ano_letivo,
            )
            .count()
        )
        letra = chr(65 + count_exist)
        nome_turma = f"{curso.sigla}-{serie.ordem}{letra}-{payload.ano_letivo}"

    if db.query(Turma).filter(Turma.nome == nome_turma).first():
        raise HTTPException(status_code=400, detail=f"Já existe uma turma chamada '{nome_turma}'.")

    turma = Turma(
        curso_id=payload.curso_id,
        serie_id=payload.serie_id,
        ano_letivo=payload.ano_letivo,
        nome=nome_turma,
        turno=payload.turno,
        max_alunos=payload.max_alunos,
        status=payload.status,
    )
    db.add(turma)
    db.flush()

    # Vincula automaticamente disciplinas ativas daquela série/curso
    discs = db.query(Disciplina).filter(
        Disciplina.curso_id == curso.id,
        Disciplina.serie_id == serie.id,
        Disciplina.status == "Ativa",
    ).all()
    for d in discs:
        db.add(TurmaDisciplina(turma_id=turma.id, disciplina_id=d.id))

    db.commit()
    turma = db.query(Turma).options(joinedload(Turma.curso), joinedload(Turma.serie)).filter(Turma.id == turma.id).first()
    register_audit(
        db, usuario=current_user, modulo="turmas", acao="abrir",
        entidade="Turma", entidade_id=turma.id, detalhes={"nome": turma.nome}, request=request
    )
    return _serialize_turma(turma, db)


@router.put("/{turma_id}", response_model=TurmaOut, summary="Atualizar turma")
def atualizar_turma(
    turma_id: int,
    payload: TurmaUpdate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permission("turmas", "editar")),
):
    turma = db.query(Turma).filter(Turma.id == turma_id).first()
    if not turma:
        raise HTTPException(status_code=404, detail="Turma não encontrada.")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(turma, k, v)
    db.commit()
    turma = db.query(Turma).options(joinedload(Turma.curso), joinedload(Turma.serie)).filter(Turma.id == turma_id).first()
    register_audit(
        db, usuario=current_user, modulo="turmas", acao="editar",
        entidade="Turma", entidade_id=turma_id, request=request
    )
    return _serialize_turma(turma, db)


@router.post("/{turma_id}/cancelar", response_model=TurmaOut, summary="Cancelar turma (altera status para Cancelada)")
def cancelar_turma(
    turma_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permission("turmas", "editar")),
):
    turma = db.query(Turma).options(joinedload(Turma.curso), joinedload(Turma.serie)).filter(Turma.id == turma_id).first()
    if not turma:
        raise HTTPException(status_code=404, detail="Turma não encontrada.")
    turma.status = "Cancelada"
    db.commit()
    register_audit(
        db, usuario=current_user, modulo="turmas", acao="cancelar",
        entidade="Turma", entidade_id=turma_id, request=request
    )
    return _serialize_turma(turma, db)


@router.get("/{turma_id}/disciplinas", response_model=List[TurmaDisciplinaOut], summary="Listar disciplinas/professores da turma")
def listar_disciplinas_turma(
    turma_id: int,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permission("turmas", "visualizar")),
):
    itens = (
        db.query(TurmaDisciplina)
        .options(joinedload(TurmaDisciplina.disciplina), joinedload(TurmaDisciplina.professor))
        .filter(TurmaDisciplina.turma_id == turma_id)
        .all()
    )
    return [
        TurmaDisciplinaOut(
            id=i.id,
            turma_id=i.turma_id,
            disciplina_id=i.disciplina_id,
            professor_id=i.professor_id,
            disciplina_nome=i.disciplina.nome if i.disciplina else None,
            disciplina_sigla=i.disciplina.sigla if i.disciplina else None,
            professor_nome=i.professor.nome if i.professor else None,
        )
        for i in itens
    ]


@router.post("/{turma_id}/disciplinas", response_model=TurmaDisciplinaOut, summary="Vincular disciplina e professor à turma")
def vincular_disciplina_turma(
    turma_id: int,
    payload: TurmaDisciplinaAssign,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permission("turmas", "editar")),
):
    if not db.query(Turma).filter(Turma.id == turma_id).first():
        raise HTTPException(status_code=404, detail="Turma não encontrada.")
    if not db.query(Disciplina).filter(Disciplina.id == payload.disciplina_id).first():
        raise HTTPException(status_code=404, detail="Disciplina não encontrada.")
    if payload.professor_id and not db.query(Professor).filter(Professor.id == payload.professor_id).first():
        raise HTTPException(status_code=404, detail="Professor não encontrado.")

    assoc = (
        db.query(TurmaDisciplina)
        .filter(TurmaDisciplina.turma_id == turma_id, TurmaDisciplina.disciplina_id == payload.disciplina_id)
        .first()
    )
    if assoc:
        assoc.professor_id = payload.professor_id
    else:
        assoc = TurmaDisciplina(
            turma_id=turma_id,
            disciplina_id=payload.disciplina_id,
            professor_id=payload.professor_id,
        )
        db.add(assoc)
    db.commit()
    assoc = (
        db.query(TurmaDisciplina)
        .options(joinedload(TurmaDisciplina.disciplina), joinedload(TurmaDisciplina.professor))
        .filter(TurmaDisciplina.id == assoc.id)
        .first()
    )
    return TurmaDisciplinaOut(
        id=assoc.id,
        turma_id=assoc.turma_id,
        disciplina_id=assoc.disciplina_id,
        professor_id=assoc.professor_id,
        disciplina_nome=assoc.disciplina.nome if assoc.disciplina else None,
        disciplina_sigla=assoc.disciplina.sigla if assoc.disciplina else None,
        professor_nome=assoc.professor.nome if assoc.professor else None,
    )


@router.get("/{turma_id}/alunos", response_model=List[TurmaAlunoOut], summary="Listar alunos matriculados na turma")
def listar_alunos_turma(
    turma_id: int,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permission("turmas", "visualizar")),
):
    turma = db.query(Turma).filter(Turma.id == turma_id).first()
    if not turma:
        raise HTTPException(status_code=404, detail="Turma não encontrada.")

    matriculas = (
        db.query(Matricula)
        .join(Aluno)
        .options(joinedload(Matricula.aluno))
        .filter(Matricula.turma_id == turma_id)
        .order_by(Aluno.nome_completo.asc())
        .all()
    )
    return [
        TurmaAlunoOut(
            matricula_id=m.id,
            aluno_id=m.aluno.id,
            matricula=m.aluno.matricula,
            nome_completo=m.aluno.nome_completo,
            nome_social=m.aluno.nome_social,
            cpf=m.aluno.cpf,
            telefone=m.aluno.telefone,
            whatsapp=m.aluno.whatsapp,
            email=m.aluno.email,
            data_matricula=m.data_matricula,
            status_matricula=m.status,
            situacao_final=m.situacao_final,
        )
        for m in matriculas
        if m.aluno is not None
    ]


@router.get("/{turma_id}/alunos/exportar/{formato}", summary="Salvar lista de alunos da turma em PDF ou Excel")
def exportar_alunos_turma(
    turma_id: int,
    formato: Literal["pdf", "excel"],
    request: Request,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permission("turmas", "visualizar")),
):
    turma = db.query(Turma).filter(Turma.id == turma_id).first()
    if not turma:
        raise HTTPException(status_code=404, detail="Turma não encontrada.")

    output_path, media_type, filename = gerar_relatorio(
        db,
        tipo="alunos_por_turma",
        formato=formato,
        turma_id=turma_id,
    )
    register_audit(
        db,
        usuario=current_user,
        modulo="turmas",
        acao=f"exportar_alunos_{formato}",
        entidade="Turma",
        entidade_id=turma_id,
        detalhes={"turma": turma.nome, "arquivo": filename},
        request=request,
    )
    return FileResponse(path=output_path, media_type=media_type, filename=filename)
