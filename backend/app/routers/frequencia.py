from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session, joinedload

from app.core.audit import register_audit
from app.core.database import get_db
from app.core.security import require_permission
from app.models.academic import Disciplina, Turma
from app.models.auth import Usuario
from app.models.grading import Aula, Frequencia, FrequenciaMensal
from app.models.student import Aluno, Matricula
from app.schemas.grading import (
    AulaFrequenciaCreate,
    AulaOut,
    FrequenciaMensalLancamentoCreate,
    FrequenciaMensalOut,
    FrequenciaResumoOut,
)
from app.services.grade_calculator import atualizar_frequencia_nas_notas, calcular_frequencia_disciplina

router = APIRouter(prefix="/api/frequencia", tags=["Módulo 10 - Frequência"])


@router.get("/aulas", response_model=List[AulaOut], summary="Listar aulas registradas")
def listar_aulas(
    turma_id: Optional[int] = None,
    disciplina_id: Optional[int] = None,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permission("frequencia", "visualizar")),
):
    q = db.query(Aula).options(joinedload(Aula.disciplina), joinedload(Aula.turma))
    if turma_id:
        q = q.filter(Aula.turma_id == turma_id)
    if disciplina_id:
        q = q.filter(Aula.disciplina_id == disciplina_id)
    aulas = q.order_by(Aula.data_aula.desc()).all()
    return [
        AulaOut(
            id=a.id,
            turma_id=a.turma_id,
            disciplina_id=a.disciplina_id,
            professor_id=a.professor_id,
            data_aula=a.data_aula,
            quantidade_aulas=a.quantidade_aulas,
            conteudo_ministrado=a.conteudo_ministrado,
            disciplina_nome=a.disciplina.nome if a.disciplina else None,
            turma_nome=a.turma.nome if a.turma else None,
        )
        for a in aulas
    ]


@router.post("/chamada", response_model=AulaOut, status_code=201, summary="Registrar aula e frequência dos alunos")
def registrar_chamada(
    payload: AulaFrequenciaCreate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permission("frequencia", "lancar")),
):
    turma = db.query(Turma).filter(Turma.id == payload.turma_id).first()
    disciplina = db.query(Disciplina).filter(Disciplina.id == payload.disciplina_id).first()
    if not turma or not disciplina:
        raise HTTPException(status_code=404, detail="Turma ou disciplina não encontrada.")

    aula = (
        db.query(Aula)
        .filter(
            Aula.turma_id == payload.turma_id,
            Aula.disciplina_id == payload.disciplina_id,
            Aula.data_aula == payload.data_aula,
        )
        .first()
    )
    if not aula:
        aula = Aula(
            turma_id=payload.turma_id,
            disciplina_id=payload.disciplina_id,
            professor_id=payload.professor_id,
            data_aula=payload.data_aula,
            quantidade_aulas=payload.quantidade_aulas,
            conteudo_ministrado=payload.conteudo_ministrado,
        )
        db.add(aula)
        db.flush()
    else:
        aula.quantidade_aulas = payload.quantidade_aulas
        aula.conteudo_ministrado = payload.conteudo_ministrado

    for reg in payload.registros:
        freq = (
            db.query(Frequencia)
            .filter(Frequencia.aula_id == aula.id, Frequencia.matricula_id == reg.matricula_id)
            .first()
        )
        if freq:
            freq.situacao = reg.situacao
            freq.observacao = reg.observacao
        else:
            db.add(
                Frequencia(
                    aula_id=aula.id,
                    matricula_id=reg.matricula_id,
                    situacao=reg.situacao,
                    observacao=reg.observacao,
                )
            )
    db.commit()

    # Atualiza status de reprovação por falta nas notas se necessário
    for reg in payload.registros:
        mat = db.query(Matricula).filter(Matricula.id == reg.matricula_id).first()
        if mat:
            atualizar_frequencia_nas_notas(db, mat, payload.disciplina_id)

    register_audit(
        db, usuario=current_user, modulo="frequencia", acao="registrar_chamada",
        entidade="Aula", entidade_id=aula.id,
        detalhes={"turma_id": payload.turma_id, "disciplina_id": payload.disciplina_id, "data": str(payload.data_aula)},
        request=request,
    )
    return AulaOut(
        id=aula.id,
        turma_id=aula.turma_id,
        disciplina_id=aula.disciplina_id,
        professor_id=aula.professor_id,
        data_aula=aula.data_aula,
        quantidade_aulas=aula.quantidade_aulas,
        conteudo_ministrado=aula.conteudo_ministrado,
        disciplina_nome=disciplina.nome,
        turma_nome=turma.nome,
    )


@router.get("/mensal", response_model=List[FrequenciaMensalOut], summary="Consultar lançamentos mensais de frequência")
def listar_frequencia_mensal(
    turma_id: Optional[int] = None,
    disciplina_id: Optional[int] = None,
    ano_letivo: Optional[int] = None,
    mes: Optional[int] = None,
    matricula_id: Optional[int] = None,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permission("frequencia", "visualizar")),
):
    q = db.query(FrequenciaMensal).options(
        joinedload(FrequenciaMensal.matricula).joinedload(Matricula.aluno)
    )
    if turma_id:
        q = q.filter(FrequenciaMensal.turma_id == turma_id)
    if disciplina_id:
        q = q.filter(FrequenciaMensal.disciplina_id == disciplina_id)
    if ano_letivo:
        q = q.filter(FrequenciaMensal.ano_letivo == ano_letivo)
    if mes:
        q = q.filter(FrequenciaMensal.mes == mes)
    if matricula_id:
        q = q.filter(FrequenciaMensal.matricula_id == matricula_id)

    rows = q.order_by(FrequenciaMensal.ano_letivo.desc(), FrequenciaMensal.mes.asc()).all()
    return [
        FrequenciaMensalOut(
            id=r.id,
            turma_id=r.turma_id,
            disciplina_id=r.disciplina_id,
            matricula_id=r.matricula_id,
            ano_letivo=r.ano_letivo,
            mes=r.mes,
            aulas_dadas=r.aulas_dadas,
            faltas=r.faltas,
            faltas_justificadas=r.faltas_justificadas,
            observacao=r.observacao,
            aluno_nome=r.matricula.aluno.nome_completo if r.matricula and r.matricula.aluno else None,
            aluno_matricula=r.matricula.aluno.matricula if r.matricula and r.matricula.aluno else None,
        )
        for r in rows
    ]


@router.post("/mensal", response_model=List[FrequenciaMensalOut], status_code=201, summary="Salvar consolidado mensal de faltas por turma e disciplina")
def salvar_frequencia_mensal(
    payload: FrequenciaMensalLancamentoCreate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permission("frequencia", "lancar")),
):
    turma = db.query(Turma).filter(Turma.id == payload.turma_id).first()
    disciplina = db.query(Disciplina).filter(Disciplina.id == payload.disciplina_id).first()
    if not turma or not disciplina:
        raise HTTPException(status_code=404, detail="Turma ou disciplina não encontrada.")

    salvos_ids: List[int] = []
    for reg in payload.registros:
        if reg.faltas + reg.faltas_justificadas > payload.aulas_dadas:
            raise HTTPException(
                status_code=400,
                detail=f"Total de faltas ({reg.faltas + reg.faltas_justificadas}) não pode exceder as aulas dadas no mês ({payload.aulas_dadas}).",
            )

        item = (
            db.query(FrequenciaMensal)
            .filter(
                FrequenciaMensal.matricula_id == reg.matricula_id,
                FrequenciaMensal.disciplina_id == payload.disciplina_id,
                FrequenciaMensal.ano_letivo == payload.ano_letivo,
                FrequenciaMensal.mes == payload.mes,
            )
            .first()
        )
        if item:
            item.turma_id = payload.turma_id
            item.professor_id = payload.professor_id
            item.aulas_dadas = payload.aulas_dadas
            item.faltas = reg.faltas
            item.faltas_justificadas = reg.faltas_justificadas
            item.observacao = reg.observacao
        else:
            item = FrequenciaMensal(
                turma_id=payload.turma_id,
                disciplina_id=payload.disciplina_id,
                matricula_id=reg.matricula_id,
                professor_id=payload.professor_id,
                ano_letivo=payload.ano_letivo,
                mes=payload.mes,
                aulas_dadas=payload.aulas_dadas,
                faltas=reg.faltas,
                faltas_justificadas=reg.faltas_justificadas,
                observacao=reg.observacao,
            )
            db.add(item)
            db.flush()
        salvos_ids.append(item.id)

    db.commit()

    for reg in payload.registros:
        mat = db.query(Matricula).filter(Matricula.id == reg.matricula_id).first()
        if mat:
            atualizar_frequencia_nas_notas(db, mat, payload.disciplina_id)

    register_audit(
        db,
        usuario=current_user,
        modulo="frequencia",
        acao="lancar_mensal",
        entidade="FrequenciaMensal",
        detalhes={
            "turma_id": payload.turma_id,
            "disciplina_id": payload.disciplina_id,
            "ano_letivo": payload.ano_letivo,
            "mes": payload.mes,
            "aulas_dadas": payload.aulas_dadas,
            "alunos": len(payload.registros),
        },
        request=request,
    )

    rows = (
        db.query(FrequenciaMensal)
        .options(joinedload(FrequenciaMensal.matricula).joinedload(Matricula.aluno))
        .filter(FrequenciaMensal.id.in_(salvos_ids))
        .all()
    )
    return [
        FrequenciaMensalOut(
            id=r.id,
            turma_id=r.turma_id,
            disciplina_id=r.disciplina_id,
            matricula_id=r.matricula_id,
            ano_letivo=r.ano_letivo,
            mes=r.mes,
            aulas_dadas=r.aulas_dadas,
            faltas=r.faltas,
            faltas_justificadas=r.faltas_justificadas,
            observacao=r.observacao,
            aluno_nome=r.matricula.aluno.nome_completo if r.matricula and r.matricula.aluno else None,
            aluno_matricula=r.matricula.aluno.matricula if r.matricula and r.matricula.aluno else None,
        )
        for r in rows
    ]


@router.get("/resumo", response_model=List[FrequenciaResumoOut], summary="Consultar apuração consolidada anual de frequência (mínimo 75%)")
def resumo_frequencia(
    turma_id: Optional[int] = None,
    disciplina_id: Optional[int] = None,
    matricula_id: Optional[int] = None,
    aluno_id: Optional[int] = None,
    ano_letivo: Optional[int] = None,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permission("frequencia", "visualizar")),
):
    q = db.query(Matricula).join(Aluno).options(joinedload(Matricula.aluno))
    if turma_id:
        q = q.filter(Matricula.turma_id == turma_id)
    if matricula_id:
        q = q.filter(Matricula.id == matricula_id)
    if aluno_id:
        q = q.filter(Matricula.aluno_id == aluno_id)
    if ano_letivo:
        q = q.filter(Matricula.ano_letivo == ano_letivo)

    matriculas = q.order_by(Aluno.nome_completo.asc()).all()
    resultado: List[FrequenciaResumoOut] = []

    for mat in matriculas:
        disc_q = db.query(Disciplina).filter(
            Disciplina.curso_id == mat.curso_id,
            Disciplina.serie_id == mat.serie_id,
        )
        if disciplina_id:
            disc_q = disc_q.filter(Disciplina.id == disciplina_id)
        for disc in disc_q.all():
            calc = calcular_frequencia_disciplina(db, mat, disc.id, ano_letivo=ano_letivo)
            resultado.append(
                FrequenciaResumoOut(
                    matricula_id=mat.id,
                    aluno_id=mat.aluno_id,
                    aluno_nome=mat.aluno.nome_completo if mat.aluno else "",
                    aluno_matricula=mat.aluno.matricula if mat.aluno else "",
                    disciplina_id=disc.id,
                    disciplina_nome=disc.nome,
                    **calc,
                )
            )
    return resultado
