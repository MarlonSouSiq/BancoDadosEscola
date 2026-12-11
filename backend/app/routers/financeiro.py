from datetime import date
from decimal import Decimal
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session, joinedload

from app.core.audit import register_audit
from app.core.database import get_db
from app.core.security import require_permission
from app.models.auth import Usuario
from app.models.financial import Mensalidade
from app.models.student import Aluno
from app.schemas.financial import (
    CarneAnualCreate,
    MensalidadeCreate,
    MensalidadeOut,
    MensalidadePagamentoInput,
)

router = APIRouter(prefix="/api/financeiro", tags=["Módulo 11 - Financeiro"])

MESES_NOMES = {
    1: "Janeiro",
    2: "Fevereiro",
    3: "Março",
    4: "Abril",
    5: "Maio",
    6: "Junho",
    7: "Julho",
    8: "Agosto",
    9: "Setembro",
    10: "Outubro",
    11: "Novembro",
    12: "Dezembro",
}


def _sincronizar_atrasados(db: Session) -> None:
    hoje = date.today()
    abertas_vencidas = (
        db.query(Mensalidade)
        .filter(Mensalidade.situacao == "Aberto", Mensalidade.vencimento < hoje)
        .all()
    )
    if abertas_vencidas:
        for m in abertas_vencidas:
            m.situacao = "Atrasado"
        db.commit()


def _serialize_mensalidade(m: Mensalidade) -> MensalidadeOut:
    return MensalidadeOut(
        id=m.id,
        aluno_id=m.aluno_id,
        aluno_nome=m.aluno.nome_completo if m.aluno else None,
        aluno_matricula=m.aluno.matricula if m.aluno else None,
        matricula_id=m.matricula_id,
        ano_referencia=m.ano_referencia,
        referencia=m.referencia,
        valor=float(m.valor),
        valor_pago=float(m.valor_pago) if m.valor_pago is not None else None,
        vencimento=m.vencimento,
        data_pagamento=m.data_pagamento,
        forma_pagamento=m.forma_pagamento,
        situacao=m.situacao,
        observacoes=m.observacoes,
        created_at=m.created_at,
    )


@router.get("/mensalidades", response_model=List[MensalidadeOut], summary="Consultar mensalidades")
def listar_mensalidades(
    aluno_id: Optional[int] = None,
    ano_referencia: Optional[int] = None,
    situacao: Optional[str] = None,
    referencia: Optional[str] = None,
    forma_pagamento: Optional[str] = None,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permission("financeiro", "visualizar")),
):
    _sincronizar_atrasados(db)
    q = db.query(Mensalidade).options(joinedload(Mensalidade.aluno))
    if aluno_id:
        q = q.filter(Mensalidade.aluno_id == aluno_id)
    if ano_referencia:
        q = q.filter(Mensalidade.ano_referencia == ano_referencia)
    if situacao:
        q = q.filter(Mensalidade.situacao == situacao)
    if referencia:
        q = q.filter(Mensalidade.referencia == referencia)
    if forma_pagamento:
        q = q.filter(Mensalidade.forma_pagamento == forma_pagamento)
    return [_serialize_mensalidade(m) for m in q.order_by(Mensalidade.vencimento.asc()).all()]


@router.get("/inadimplencia", response_model=List[MensalidadeOut], summary="Listar parcelas inadimplentes")
def listar_inadimplencia(
    aluno_id: Optional[int] = None,
    ano_referencia: Optional[int] = None,
    referencia: Optional[str] = None,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permission("financeiro", "visualizar")),
):
    _sincronizar_atrasados(db)
    q = (
        db.query(Mensalidade)
        .options(joinedload(Mensalidade.aluno))
        .filter(Mensalidade.situacao == "Atrasado")
    )
    if aluno_id:
        q = q.filter(Mensalidade.aluno_id == aluno_id)
    if ano_referencia:
        q = q.filter(Mensalidade.ano_referencia == ano_referencia)
    if referencia:
        q = q.filter(Mensalidade.referencia == referencia)
    return [_serialize_mensalidade(m) for m in q.order_by(Mensalidade.vencimento.asc()).all()]


@router.post("/mensalidades", response_model=MensalidadeOut, status_code=201, summary="Lançar mensalidade individual")
def criar_mensalidade(
    payload: MensalidadeCreate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permission("financeiro", "criar")),
):
    if not db.query(Aluno).filter(Aluno.id == payload.aluno_id).first():
        raise HTTPException(status_code=404, detail="Aluno não encontrado.")

    dup = (
        db.query(Mensalidade)
        .filter(
            Mensalidade.aluno_id == payload.aluno_id,
            Mensalidade.ano_referencia == payload.ano_referencia,
            Mensalidade.referencia == payload.referencia,
        )
        .first()
    )
    if dup:
        raise HTTPException(status_code=400, detail="Já existe parcela cadastrada para este aluno/referência.")

    situacao = "Atrasado" if payload.vencimento < date.today() else "Aberto"
    men = Mensalidade(
        aluno_id=payload.aluno_id,
        matricula_id=payload.matricula_id,
        ano_referencia=payload.ano_referencia,
        referencia=payload.referencia,
        valor=Decimal(str(payload.valor)),
        vencimento=payload.vencimento,
        situacao=situacao,
        observacoes=payload.observacoes,
    )
    db.add(men)
    db.commit()
    men = db.query(Mensalidade).options(joinedload(Mensalidade.aluno)).filter(Mensalidade.id == men.id).first()
    register_audit(
        db, usuario=current_user, modulo="financeiro", acao="criar_mensalidade",
        entidade="Mensalidade", entidade_id=men.id, request=request
    )
    return _serialize_mensalidade(men)


@router.post("/carne", response_model=List[MensalidadeOut], status_code=201, summary="Gerar carnê anual de mensalidades")
def gerar_carne_anual(
    payload: CarneAnualCreate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permission("financeiro", "criar")),
):
    if not db.query(Aluno).filter(Aluno.id == payload.aluno_id).first():
        raise HTTPException(status_code=404, detail="Aluno não encontrado.")

    hoje = date.today()
    criadas: List[Mensalidade] = []

    if payload.incluir_matricula:
        existe_mat = (
            db.query(Mensalidade)
            .filter(
                Mensalidade.aluno_id == payload.aluno_id,
                Mensalidade.ano_referencia == payload.ano_referencia,
                Mensalidade.referencia == "Matrícula",
            )
            .first()
        )
        if not existe_mat:
            venc = date(payload.ano_referencia, 1, payload.dia_vencimento)
            criadas.append(
                Mensalidade(
                    aluno_id=payload.aluno_id,
                    matricula_id=payload.matricula_id,
                    ano_referencia=payload.ano_referencia,
                    referencia="Matrícula",
                    valor=Decimal(str(payload.valor_matricula)),
                    vencimento=venc,
                    situacao="Atrasado" if venc < hoje else "Aberto",
                )
            )

    for mes in range(payload.mes_inicio, payload.mes_fim + 1):
        ref = MESES_NOMES[mes]
        existe = (
            db.query(Mensalidade)
            .filter(
                Mensalidade.aluno_id == payload.aluno_id,
                Mensalidade.ano_referencia == payload.ano_referencia,
                Mensalidade.referencia == ref,
            )
            .first()
        )
        if existe:
            continue
        venc = date(payload.ano_referencia, mes, payload.dia_vencimento)
        criadas.append(
            Mensalidade(
                aluno_id=payload.aluno_id,
                matricula_id=payload.matricula_id,
                ano_referencia=payload.ano_referencia,
                referencia=ref,
                valor=Decimal(str(payload.valor_mensalidade)),
                vencimento=venc,
                situacao="Atrasado" if venc < hoje else "Aberto",
            )
        )

    db.add_all(criadas)
    db.commit()
    ids = [c.id for c in criadas]
    register_audit(
        db, usuario=current_user, modulo="financeiro", acao="gerar_carne",
        entidade="Mensalidade", detalhes={"aluno_id": payload.aluno_id, "quantidade": len(ids)}, request=request
    )
    if not ids:
        return []
    rows = db.query(Mensalidade).options(joinedload(Mensalidade.aluno)).filter(Mensalidade.id.in_(ids)).all()
    return [_serialize_mensalidade(r) for r in rows]


@router.post("/mensalidades/{mensalidade_id}/pagar", response_model=MensalidadeOut, summary="Registrar recebimento de mensalidade")
def pagar_mensalidade(
    mensalidade_id: int,
    payload: MensalidadePagamentoInput,
    request: Request,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permission("financeiro", "receber")),
):
    men = db.query(Mensalidade).options(joinedload(Mensalidade.aluno)).filter(Mensalidade.id == mensalidade_id).first()
    if not men:
        raise HTTPException(status_code=404, detail="Mensalidade não encontrada.")
    if men.situacao == "Cancelado":
        raise HTTPException(status_code=400, detail="Não é possível receber uma mensalidade cancelada.")

    men.data_pagamento = payload.data_pagamento
    men.forma_pagamento = payload.forma_pagamento
    men.valor_pago = Decimal(str(payload.valor_pago)) if payload.valor_pago is not None else men.valor
    men.situacao = "Pago"
    if payload.observacoes:
        men.observacoes = payload.observacoes

    db.commit()
    db.refresh(men)
    register_audit(
        db, usuario=current_user, modulo="financeiro", acao="receber_pagamento",
        entidade="Mensalidade", entidade_id=mensalidade_id,
        detalhes={"valor_pago": float(men.valor_pago), "forma": men.forma_pagamento}, request=request
    )
    return _serialize_mensalidade(men)


@router.post("/mensalidades/{mensalidade_id}/cancelar", response_model=MensalidadeOut, summary="Cancelar mensalidade")
def cancelar_mensalidade(
    mensalidade_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permission("financeiro", "cancelar")),
):
    men = db.query(Mensalidade).options(joinedload(Mensalidade.aluno)).filter(Mensalidade.id == mensalidade_id).first()
    if not men:
        raise HTTPException(status_code=404, detail="Mensalidade não encontrada.")
    men.situacao = "Cancelado"
    db.commit()
    db.refresh(men)
    register_audit(
        db, usuario=current_user, modulo="financeiro", acao="cancelar_mensalidade",
        entidade="Mensalidade", entidade_id=mensalidade_id, request=request
    )
    return _serialize_mensalidade(men)
