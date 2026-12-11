from decimal import Decimal, ROUND_HALF_UP
from typing import Optional

from sqlalchemy.orm import Session

from app.models.academic import Disciplina, Serie
from app.models.grading import Aula, Frequencia, FrequenciaMensal, Nota
from app.models.student import Aluno, Matricula


def _to_float(val: Optional[Decimal | float]) -> Optional[float]:
    if val is None:
        return None
    return float(val)


def _round2(val: float) -> Decimal:
    return Decimal(str(val)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def calcular_nota_bimestre(nota: Optional[float], recuperacao: Optional[float]) -> Optional[float]:
    if nota is None:
        return None
    if nota < 6.0 and recuperacao is not None:
        return round(max(nota, recuperacao), 2)
    return round(nota, 2)


def calcular_frequencia_disciplina(db: Session, matricula: Matricula, disciplina_id: int, ano_letivo: Optional[int] = None) -> dict:
    ano = ano_letivo or matricula.ano_letivo
    mensais = (
        db.query(FrequenciaMensal)
        .filter(
            FrequenciaMensal.matricula_id == matricula.id,
            FrequenciaMensal.disciplina_id == disciplina_id,
            FrequenciaMensal.ano_letivo == ano,
        )
        .all()
    )

    if mensais:
        total_aulas = sum(m.aulas_dadas for m in mensais)
        total_faltas = sum(m.faltas for m in mensais)
        total_faltas_justificadas = sum(m.faltas_justificadas for m in mensais)
        total_presencas = max(0, total_aulas - total_faltas - total_faltas_justificadas)
        if total_aulas == 0:
            percentual = 100.0
        else:
            percentual = round(((total_presencas + total_faltas_justificadas) / total_aulas) * 100.0, 2)
        situacao_freq = "Reprovado por Falta" if (total_aulas > 0 and percentual < 75.0) else "Regular"
        return {
            "meses_lancados": len(mensais),
            "total_aulas": total_aulas,
            "total_presencas": total_presencas,
            "total_faltas": total_faltas,
            "total_faltas_justificadas": total_faltas_justificadas,
            "percentual_frequencia": percentual,
            "situacao_frequencia": situacao_freq,
        }

    aulas = (
        db.query(Aula)
        .filter(Aula.turma_id == matricula.turma_id, Aula.disciplina_id == disciplina_id)
        .all()
    )
    if not aulas:
        return {
            "meses_lancados": 0,
            "total_aulas": 0,
            "total_presencas": 0,
            "total_faltas": 0,
            "total_faltas_justificadas": 0,
            "percentual_frequencia": 100.0,
            "situacao_frequencia": "Regular",
        }

    aula_ids = [a.id for a in aulas]
    qtd_por_aula = {a.id: a.quantidade_aulas for a in aulas}
    freqs = (
        db.query(Frequencia)
        .filter(Frequencia.matricula_id == matricula.id, Frequencia.aula_id.in_(aula_ids))
        .all()
    )
    freq_map = {f.aula_id: f.situacao for f in freqs}

    total_aulas = 0
    total_presencas = 0
    total_faltas = 0
    total_faltas_justificadas = 0

    for aula_id, qtd in qtd_por_aula.items():
        situacao = freq_map.get(aula_id)
        if situacao is None:
            continue
        total_aulas += qtd
        if situacao == "Presença":
            total_presencas += qtd
        elif situacao == "Falta":
            total_faltas += qtd
        elif situacao == "Falta Justificada":
            total_faltas_justificadas += qtd

    if total_aulas == 0:
        percentual = 100.0
    else:
        percentual = round(((total_presencas + total_faltas_justificadas) / total_aulas) * 100.0, 2)

    situacao_freq = "Reprovado por Falta" if (total_aulas > 0 and percentual < 75.0) else "Regular"
    return {
        "meses_lancados": 0,
        "total_aulas": total_aulas,
        "total_presencas": total_presencas,
        "total_faltas": total_faltas,
        "total_faltas_justificadas": total_faltas_justificadas,
        "percentual_frequencia": percentual,
        "situacao_frequencia": situacao_freq,
    }


def recalcular_nota_obj(nota_obj: Nota, percentual_frequencia: Optional[float] = None) -> Nota:
    b1 = calcular_nota_bimestre(_to_float(nota_obj.nota_b1), _to_float(nota_obj.recuperacao_b1))
    b2 = calcular_nota_bimestre(_to_float(nota_obj.nota_b2), _to_float(nota_obj.recuperacao_b2))
    b3 = calcular_nota_bimestre(_to_float(nota_obj.nota_b3), _to_float(nota_obj.recuperacao_b3))
    b4 = calcular_nota_bimestre(_to_float(nota_obj.nota_b4), _to_float(nota_obj.recuperacao_b4))

    nota_obj.nota_final_b1 = _round2(b1) if b1 is not None else None
    nota_obj.nota_final_b2 = _round2(b2) if b2 is not None else None
    nota_obj.nota_final_b3 = _round2(b3) if b3 is not None else None
    nota_obj.nota_final_b4 = _round2(b4) if b4 is not None else None

    if b1 is not None and b2 is not None and b3 is not None and b4 is not None:
        nota_ano = round((b1 + b2 + b3 + b4) / 4.0, 2)
        nota_obj.nota_ano = _round2(nota_ano)

        rec_final = _to_float(nota_obj.recuperacao_final)
        if nota_ano < 6.0 and rec_final is not None:
            nota_final_ano = round(max(nota_ano, rec_final), 2)
        else:
            nota_final_ano = nota_ano
        nota_obj.nota_final_ano = _round2(nota_final_ano)

        if percentual_frequencia is not None and percentual_frequencia < 75.0:
            nota_obj.resultado_final = "REPROVADO POR FALTA"
        elif nota_final_ano >= 6.0:
            nota_obj.resultado_final = "APROVADO"
        else:
            nota_obj.resultado_final = "REPROVADO"
    else:
        nota_obj.nota_ano = None
        nota_obj.nota_final_ano = None
        if percentual_frequencia is not None and percentual_frequencia < 75.0:
            nota_obj.resultado_final = "REPROVADO POR FALTA"
        else:
            nota_obj.resultado_final = "CURSANDO"

    return nota_obj


def atualizar_frequencia_nas_notas(db: Session, matricula: Matricula, disciplina_id: int) -> None:
    freq_info = calcular_frequencia_disciplina(db, matricula, disciplina_id)
    nota = (
        db.query(Nota)
        .filter(Nota.matricula_id == matricula.id, Nota.disciplina_id == disciplina_id)
        .first()
    )
    if nota:
        recalcular_nota_obj(nota, freq_info["percentual_frequencia"])
        db.commit()


def executar_progressao_automatica(db: Session, matricula_id: int) -> dict:
    matricula = db.query(Matricula).filter(Matricula.id == matricula_id).first()
    if not matricula:
        raise ValueError("Matrícula não encontrada.")

    aluno = db.query(Aluno).filter(Aluno.id == matricula.aluno_id).first()
    serie_atual = db.query(Serie).filter(Serie.id == matricula.serie_id).first()

    disciplinas = (
        db.query(Disciplina)
        .filter(
            Disciplina.curso_id == matricula.curso_id,
            Disciplina.serie_id == matricula.serie_id,
            Disciplina.status == "Ativa",
        )
        .all()
    )
    if not disciplinas:
        raise ValueError("Nenhuma disciplina ativa encontrada para esta série.")

    notas_map = {
        n.disciplina_id: n
        for n in db.query(Nota).filter(Nota.matricula_id == matricula.id).all()
    }

    reprovado_falta = False
    reprovado_nota = False
    pendente = False

    for disc in disciplinas:
        freq_info = calcular_frequencia_disciplina(db, matricula, disc.id)
        nota = notas_map.get(disc.id)
        if not nota:
            pendente = True
            if freq_info["total_aulas"] > 0 and freq_info["percentual_frequencia"] < 75.0:
                reprovado_falta = True
            continue

        recalcular_nota_obj(nota, freq_info["percentual_frequencia"])
        if nota.resultado_final == "REPROVADO POR FALTA":
            reprovado_falta = True
        elif nota.resultado_final == "REPROVADO":
            reprovado_nota = True
        elif nota.resultado_final == "CURSANDO":
            pendente = True

    proxima_serie = (
        db.query(Serie)
        .filter(Serie.curso_id == matricula.curso_id, Serie.ordem > serie_atual.ordem)
        .order_by(Serie.ordem.asc())
        .first()
    )

    if reprovado_falta:
        matricula.situacao_final = "Reprovado por Falta"
        matricula.status = "Reprovada"
        db.commit()
        return {
            "matricula_id": matricula.id,
            "aluno_id": aluno.id,
            "aluno_nome": aluno.nome_completo,
            "situacao_consolidada": "Reprovado por Falta",
            "serie_anterior": serie_atual.nome,
            "proxima_serie": None,
            "novo_status_aluno": aluno.status,
            "mensagem": "Aluno reprovado por frequência inferior a 75%.",
        }

    if pendente and not reprovado_nota:
        db.commit()
        return {
            "matricula_id": matricula.id,
            "aluno_id": aluno.id,
            "aluno_nome": aluno.nome_completo,
            "situacao_consolidada": "Cursando",
            "serie_anterior": serie_atual.nome,
            "proxima_serie": None,
            "novo_status_aluno": aluno.status,
            "mensagem": "Existem disciplinas sem todas as 4 notas bimestrais lançadas.",
        }

    if reprovado_nota:
        matricula.situacao_final = "Reprovado"
        matricula.status = "Reprovada"
        db.commit()
        return {
            "matricula_id": matricula.id,
            "aluno_id": aluno.id,
            "aluno_nome": aluno.nome_completo,
            "situacao_consolidada": "Reprovado",
            "serie_anterior": serie_atual.nome,
            "proxima_serie": None,
            "novo_status_aluno": aluno.status,
            "mensagem": "Aluno reprovado por nota final anual inferior a 6,0.",
        }

    # Aprovado em todas as disciplinas!
    if proxima_serie:
        matricula.situacao_final = "Aprovado"
        matricula.status = "Concluida"
        db.commit()
        return {
            "matricula_id": matricula.id,
            "aluno_id": aluno.id,
            "aluno_nome": aluno.nome_completo,
            "situacao_consolidada": "Aprovado",
            "serie_anterior": serie_atual.nome,
            "proxima_serie": proxima_serie.nome,
            "novo_status_aluno": aluno.status,
            "mensagem": f"Progressão automática liberada: {serie_atual.nome} -> {proxima_serie.nome}.",
        }
    else:
        matricula.situacao_final = "Curso Finalizado"
        matricula.status = "Concluida"
        aluno.status = "Formado"
        db.commit()
        return {
            "matricula_id": matricula.id,
            "aluno_id": aluno.id,
            "aluno_nome": aluno.nome_completo,
            "situacao_consolidada": "Curso Finalizado",
            "serie_anterior": serie_atual.nome,
            "proxima_serie": "CURSO FINALIZADO",
            "novo_status_aluno": aluno.status,
            "mensagem": f"Aluno concluiu {serie_atual.nome} — CURSO FINALIZADO! Status atualizado para Formado.",
        }
