from decimal import Decimal
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session, joinedload

from app.core.audit import register_audit
from app.core.database import get_db
from app.core.security import require_permission
from app.models.academic import Disciplina
from app.models.auth import Usuario
from app.models.grading import Nota
from app.models.student import Matricula
from app.schemas.grading import NotaLancamentoInput, NotaOut, ProgressaoResultOut
from app.services.grade_calculator import (
    calcular_frequencia_disciplina,
    executar_progressao_automatica,
    recalcular_nota_obj,
)

router = APIRouter(prefix="/api/notas", tags=["Módulo 9 - Lançamento de Notas e Progressão"])


def _to_dec(val: Optional[float]) -> Optional[Decimal]:
    return Decimal(str(val)) if val is not None else None


def _serialize_nota(n: Nota, db: Session) -> NotaOut:
    freq_info = calcular_frequencia_disciplina(db, n.matricula, n.disciplina_id)
    return NotaOut(
        id=n.id,
        matricula_id=n.matricula_id,
        disciplina_id=n.disciplina_id,
        disciplina_nome=n.disciplina.nome if n.disciplina else None,
        disciplina_sigla=n.disciplina.sigla if n.disciplina else None,
        aluno_nome=n.matricula.aluno.nome_completo if n.matricula and n.matricula.aluno else None,
        aluno_matricula=n.matricula.aluno.matricula if n.matricula and n.matricula.aluno else None,
        nota_b1=float(n.nota_b1) if n.nota_b1 is not None else None,
        recuperacao_b1=float(n.recuperacao_b1) if n.recuperacao_b1 is not None else None,
        nota_final_b1=float(n.nota_final_b1) if n.nota_final_b1 is not None else None,
        nota_b2=float(n.nota_b2) if n.nota_b2 is not None else None,
        recuperacao_b2=float(n.recuperacao_b2) if n.recuperacao_b2 is not None else None,
        nota_final_b2=float(n.nota_final_b2) if n.nota_final_b2 is not None else None,
        nota_b3=float(n.nota_b3) if n.nota_b3 is not None else None,
        recuperacao_b3=float(n.recuperacao_b3) if n.recuperacao_b3 is not None else None,
        nota_final_b3=float(n.nota_final_b3) if n.nota_final_b3 is not None else None,
        nota_b4=float(n.nota_b4) if n.nota_b4 is not None else None,
        recuperacao_b4=float(n.recuperacao_b4) if n.recuperacao_b4 is not None else None,
        nota_final_b4=float(n.nota_final_b4) if n.nota_final_b4 is not None else None,
        nota_ano=float(n.nota_ano) if n.nota_ano is not None else None,
        recuperacao_final=float(n.recuperacao_final) if n.recuperacao_final is not None else None,
        nota_final_ano=float(n.nota_final_ano) if n.nota_final_ano is not None else None,
        resultado_final=n.resultado_final or "CURSANDO",
        percentual_frequencia=freq_info["percentual_frequencia"],
    )


@router.get("", response_model=List[NotaOut], summary="Consultar notas por matrícula, turma ou disciplina")
def listar_notas(
    matricula_id: Optional[int] = None,
    turma_id: Optional[int] = None,
    disciplina_id: Optional[int] = None,
    aluno_id: Optional[int] = None,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permission("notas", "visualizar")),
):
    q = db.query(Nota).options(
        joinedload(Nota.disciplina),
        joinedload(Nota.matricula).joinedload(Matricula.aluno),
    )
    if matricula_id:
        q = q.filter(Nota.matricula_id == matricula_id)
    if disciplina_id:
        q = q.filter(Nota.disciplina_id == disciplina_id)
    if turma_id:
        q = q.join(Matricula).filter(Matricula.turma_id == turma_id)
    if aluno_id:
        q = q.join(Matricula, isouter=True).filter(Matricula.aluno_id == aluno_id)
    return [_serialize_nota(n, db) for n in q.all()]


@router.post("/lancar", response_model=NotaOut, summary="Lançar e calcular notas bimestrais e final automaticamente")
def lancar_nota(
    payload: NotaLancamentoInput,
    request: Request,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permission("notas", "lancar")),
):
    matricula = db.query(Matricula).filter(Matricula.id == payload.matricula_id).first()
    disciplina = db.query(Disciplina).filter(Disciplina.id == payload.disciplina_id).first()
    if not matricula or not disciplina:
        raise HTTPException(status_code=404, detail="Matrícula ou disciplina não encontrada.")

    nota = (
        db.query(Nota)
        .filter(Nota.matricula_id == payload.matricula_id, Nota.disciplina_id == payload.disciplina_id)
        .first()
    )
    if not nota:
        nota = Nota(matricula_id=payload.matricula_id, disciplina_id=payload.disciplina_id)
        db.add(nota)

    fields = [
        "nota_b1", "recuperacao_b1",
        "nota_b2", "recuperacao_b2",
        "nota_b3", "recuperacao_b3",
        "nota_b4", "recuperacao_b4",
        "recuperacao_final",
    ]
    data = payload.model_dump(exclude_unset=True)
    for f in fields:
        if f in data:
            setattr(nota, f, _to_dec(data[f]))

    freq_info = calcular_frequencia_disciplina(db, matricula, disciplina.id)
    recalcular_nota_obj(nota, freq_info["percentual_frequencia"])

    db.commit()
    nota = (
        db.query(Nota)
        .options(joinedload(Nota.disciplina), joinedload(Nota.matricula).joinedload(Matricula.aluno))
        .filter(Nota.id == nota.id)
        .first()
    )
    register_audit(
        db, usuario=current_user, modulo="notas", acao="lancar",
        entidade="Nota", entidade_id=nota.id,
        detalhes={"matricula_id": payload.matricula_id, "disciplina_id": payload.disciplina_id, "resultado": nota.resultado_final},
        request=request,
    )
    return _serialize_nota(nota, db)


@router.post("/progressao/{matricula_id}", response_model=ProgressaoResultOut, summary="Executar progressão automática de série/conclusão")
def progredir_aluno(
    matricula_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permission("notas", "progredir")),
):
    try:
        resultado = executar_progressao_automatica(db, matricula_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    register_audit(
        db, usuario=current_user, modulo="notas", acao="progressao_automatica",
        entidade="Matricula", entidade_id=matricula_id, detalhes=resultado, request=request
    )
    return ProgressaoResultOut(**resultado)
