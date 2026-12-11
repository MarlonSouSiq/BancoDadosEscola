from datetime import date

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import require_permission
from app.models.academic import Curso, Turma
from app.models.auth import Usuario
from app.models.financial import Mensalidade
from app.models.grading import Nota
from app.models.student import Aluno, Matricula
from app.routers.financeiro import MESES_NOMES, _sincronizar_atrasados
from app.schemas.system import DashboardResumoOut

router = APIRouter(prefix="/api/dashboard", tags=["Módulo 12 - Dashboard"])


@router.get("", response_model=DashboardResumoOut, summary="Indicadores e gráficos do Dashboard")
def obter_dashboard(
    ano_letivo: int = 2026,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permission("dashboard", "visualizar")),
):
    _sincronizar_atrasados(db)
    hoje = date.today()
    mes_atual_nome = MESES_NOMES[hoje.month]

    total_alunos = db.query(Aluno).count()
    total_cursos = db.query(Curso).filter(Curso.status == "Ativo").count()
    total_turmas = db.query(Turma).filter(Turma.status != "Cancelada").count()

    alunos_aprovados = (
        db.query(Matricula)
        .filter(Matricula.situacao_final.in_(["Aprovado", "Curso Finalizado"]))
        .count()
    )
    alunos_reprovados = (
        db.query(Matricula)
        .filter(Matricula.situacao_final.in_(["Reprovado", "Reprovado por Falta"]))
        .count()
    )

    inadimplentes = (
        db.query(func.count(func.distinct(Mensalidade.aluno_id)))
        .filter(Mensalidade.situacao == "Atrasado")
        .scalar()
        or 0
    )

    receita_mensal = float(
        db.query(func.coalesce(func.sum(Mensalidade.valor_pago), 0))
        .filter(
            Mensalidade.situacao == "Pago",
            Mensalidade.ano_referencia == ano_letivo,
            Mensalidade.referencia == mes_atual_nome,
        )
        .scalar()
        or 0
    )

    receita_prevista_mes = float(
        db.query(func.coalesce(func.sum(Mensalidade.valor), 0))
        .filter(
            Mensalidade.situacao != "Cancelado",
            Mensalidade.ano_referencia == ano_letivo,
            Mensalidade.referencia == mes_atual_nome,
        )
        .scalar()
        or 0
    )

    # Gráfico Acadêmico (distribuição de resultados das notas)
    res_counts = (
        db.query(Nota.resultado_final, func.count(Nota.id))
        .group_by(Nota.resultado_final)
        .all()
    )
    grafico_academico = [
        {"status": r[0] or "CURSANDO", "quantidade": r[1]}
        for r in res_counts
    ]
    if not grafico_academico:
        grafico_academico = [
            {"status": "CURSANDO", "quantidade": db.query(Matricula).filter(Matricula.status == "Ativa").count()}
        ]

    # Gráfico Financeiro por mês/referência
    referencias_ordem = ["Matrícula"] + [MESES_NOMES[i] for i in range(1, 13)]
    men_rows = (
        db.query(Mensalidade)
        .filter(Mensalidade.ano_referencia == ano_letivo, Mensalidade.situacao != "Cancelado")
        .all()
    )
    fin_agg = {ref: {"referencia": ref, "recebido": 0.0, "aberto": 0.0, "atrasado": 0.0} for ref in referencias_ordem}
    for m in men_rows:
        bucket = fin_agg.get(m.referencia)
        if not bucket:
            continue
        if m.situacao == "Pago":
            bucket["recebido"] += float(m.valor_pago or m.valor)
        elif m.situacao == "Atrasado":
            bucket["atrasado"] += float(m.valor)
        elif m.situacao == "Aberto":
            bucket["aberto"] += float(m.valor)

    grafico_financeiro = [
        v for v in fin_agg.values()
        if (v["recebido"] + v["aberto"] + v["atrasado"]) > 0
    ]

    # Alunos por curso
    cursos = db.query(Curso).all()
    alunos_por_curso = []
    for c in cursos:
        qtd = (
            db.query(func.count(func.distinct(Matricula.aluno_id)))
            .filter(Matricula.curso_id == c.id, Matricula.status.in_(["Ativa", "Rematriculada", "Concluida"]))
            .scalar()
            or 0
        )
        alunos_por_curso.append({"curso": c.sigla, "nome": c.nome, "alunos": qtd})

    return DashboardResumoOut(
        total_alunos=total_alunos,
        total_cursos=total_cursos,
        total_turmas=total_turmas,
        alunos_aprovados=alunos_aprovados,
        alunos_reprovados=alunos_reprovados,
        inadimplentes=inadimplentes,
        receita_mensal=receita_mensal,
        receita_prevista_mes=receita_prevista_mes,
        grafico_academico=grafico_academico,
        grafico_financeiro=grafico_financeiro,
        alunos_por_curso=alunos_por_curso,
    )
