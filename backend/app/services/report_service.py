from datetime import date, datetime
from pathlib import Path
from typing import Any, List, Optional, Tuple

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from sqlalchemy.orm import Session, joinedload

from app.core.config import settings
from app.models.academic import Curso, Disciplina, Professor, Serie, Turma
from app.models.financial import Mensalidade
from app.models.grading import Nota
from app.models.student import Aluno, Matricula
from app.models.system import ConfiguracaoSistema
from app.services.grade_calculator import calcular_frequencia_disciplina


def _get_instituicao_nome(db: Session) -> str:
    cfg = db.query(ConfiguracaoSistema).filter(ConfiguracaoSistema.chave == "nome_instituicao").first()
    return cfg.valor if cfg else "Escola Técnica"


def _gerar_excel(
    titulo: str,
    headers: List[str],
    rows: List[List[Any]],
    output_path: Path,
) -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = titulo[:31]

    ws.append([titulo])
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=max(1, len(headers)))
    title_cell = ws.cell(row=1, column=1)
    title_cell.font = Font(size=14, bold=True, color="2A3C50")
    title_cell.alignment = Alignment(horizontal="left", vertical="center")
    ws.row_dimensions[1].height = 28

    ws.append([f"Emitido em: {datetime.now().strftime('%d/%m/%Y %H:%M')}"])
    ws.append([])

    header_fill = PatternFill(start_color="3F5873", end_color="3F5873", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF")

    ws.append(headers)
    header_row_idx = 4
    for col_idx in range(1, len(headers) + 1):
        cell = ws.cell(row=header_row_idx, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")

    for row in rows:
        ws.append(row)

    for col_idx, col in enumerate(ws.columns, start=1):
        max_len = 0
        col_letter = get_column_letter(col_idx)
        for cell in col:
            val_str = str(cell.value or "")
            if cell.row >= 4 and len(val_str) > max_len:
                max_len = len(val_str)
        ws.column_dimensions[col_letter].width = min(max(max_len + 4, 12), 45)

    wb.save(output_path)


def _gerar_pdf(
    instituicao: str,
    titulo: str,
    subtitulo: str,
    headers: List[str],
    rows: List[List[Any]],
    output_path: Path,
) -> None:
    page_size = landscape(A4) if len(headers) > 6 else A4
    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=page_size,
        leftMargin=1.2 * cm,
        rightMargin=1.2 * cm,
        topMargin=1.2 * cm,
        bottomMargin=1.2 * cm,
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "EscolaTitle",
        parent=styles["Heading1"],
        fontSize=15,
        textColor=colors.HexColor("#2A3C50"),
        spaceAfter=4,
    )
    sub_style = ParagraphStyle(
        "EscolaSub",
        parent=styles["Normal"],
        fontSize=9.5,
        textColor=colors.HexColor("#4F5A66"),
        spaceAfter=10,
    )
    cell_style = ParagraphStyle(
        "Cell",
        parent=styles["Normal"],
        fontSize=8,
        leading=10,
    )

    elements = [
        Paragraph(instituicao, sub_style),
        Paragraph(titulo, title_style),
        Paragraph(f"{subtitulo} — Emitido em {datetime.now().strftime('%d/%m/%Y %H:%M')}", sub_style),
        Spacer(1, 6),
    ]

    table_data = [[Paragraph(f"<b>{h}</b>", cell_style) for h in headers]]
    for row in rows:
        table_data.append([Paragraph(str(c if c is not None else "-"), cell_style) for c in row])

    if not rows:
        table_data.append([Paragraph("Nenhum registro encontrado.", cell_style)] + [""] * (len(headers) - 1))

    table = Table(table_data, repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#3F5873")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#C7CDD6")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F4F5F7")]),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    elements.append(table)
    doc.build(elements)


def gerar_relatorio(
    db: Session,
    tipo: str,
    formato: str,
    turma_id: Optional[int] = None,
    aluno_id: Optional[int] = None,
    ano_letivo: Optional[int] = None,
) -> Tuple[Path, str, str]:
    settings.ensure_directories()
    instituicao = _get_instituicao_nome(db)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")

    titulo = ""
    subtitulo = ""
    headers: List[str] = []
    rows: List[List[Any]] = []

    if tipo == "alunos_por_turma":
        titulo = "Relatório de Alunos por Turma"
        subtitulo = "Listagem oficial de enturmação"
        headers = ["Turma", "Curso", "Série", "Matrícula", "Aluno", "CPF", "Telefone", "Status"]
        q = (
            db.query(Matricula)
            .join(Aluno)
            .options(
                joinedload(Matricula.aluno),
                joinedload(Matricula.turma),
                joinedload(Matricula.curso),
                joinedload(Matricula.serie),
            )
        )
        if turma_id:
            q = q.filter(Matricula.turma_id == turma_id)
        if ano_letivo:
            q = q.filter(Matricula.ano_letivo == ano_letivo)
        for m in q.order_by(Aluno.nome_completo.asc()).all():
            rows.append([
                m.turma.nome if m.turma else "-",
                m.curso.nome if m.curso else "-",
                m.serie.nome if m.serie else "-",
                m.aluno.matricula if m.aluno else "-",
                m.aluno.nome_completo if m.aluno else "-",
                m.aluno.cpf if m.aluno else "-",
                m.aluno.telefone or "-",
                m.status,
            ])

    elif tipo == "boletim":
        titulo = "Boletim Escolar"
        subtitulo = "Desempenho bimestral, nota anual e frequência"
        headers = ["Aluno", "Turma", "Disciplina", "B1", "B2", "B3", "B4", "Nota Ano", "Rec. Final", "Final", "Freq %", "Resultado"]
        q = db.query(Nota).options(
            joinedload(Nota.disciplina),
            joinedload(Nota.matricula).joinedload(Matricula.aluno),
            joinedload(Nota.matricula).joinedload(Matricula.turma),
        )
        if aluno_id:
            q = q.join(Matricula).filter(Matricula.aluno_id == aluno_id)
        if turma_id:
            q = q.join(Matricula, isouter=True).filter(Matricula.turma_id == turma_id)
        for n in q.all():
            freq = calcular_frequencia_disciplina(db, n.matricula, n.disciplina_id)
            rows.append([
                n.matricula.aluno.nome_completo if n.matricula and n.matricula.aluno else "-",
                n.matricula.turma.nome if n.matricula and n.matricula.turma else "-",
                n.disciplina.nome if n.disciplina else "-",
                float(n.nota_final_b1) if n.nota_final_b1 is not None else "-",
                float(n.nota_final_b2) if n.nota_final_b2 is not None else "-",
                float(n.nota_final_b3) if n.nota_final_b3 is not None else "-",
                float(n.nota_final_b4) if n.nota_final_b4 is not None else "-",
                float(n.nota_ano) if n.nota_ano is not None else "-",
                float(n.recuperacao_final) if n.recuperacao_final is not None else "-",
                float(n.nota_final_ano) if n.nota_final_ano is not None else "-",
                f"{freq['percentual_frequencia']:.1f}%",
                n.resultado_final,
            ])

    elif tipo == "historico":
        titulo = "Histórico Escolar"
        subtitulo = "Trajetória acadêmica por matrícula e série"
        headers = ["Matrícula", "Aluno", "Ano", "Curso", "Série", "Turma", "Data Matrícula", "Status", "Situação Final"]
        q = db.query(Matricula).options(
            joinedload(Matricula.aluno),
            joinedload(Matricula.curso),
            joinedload(Matricula.serie),
            joinedload(Matricula.turma),
        )
        if aluno_id:
            q = q.filter(Matricula.aluno_id == aluno_id)
        for m in q.order_by(Matricula.ano_letivo.asc()).all():
            rows.append([
                m.aluno.matricula if m.aluno else "-",
                m.aluno.nome_completo if m.aluno else "-",
                m.ano_letivo,
                m.curso.nome if m.curso else "-",
                m.serie.nome if m.serie else "-",
                m.turma.nome if m.turma else "-",
                m.data_matricula.strftime("%d/%m/%Y") if m.data_matricula else "-",
                m.status,
                m.situacao_final or "-",
            ])

    elif tipo == "frequencia":
        titulo = "Relatório de Frequência"
        subtitulo = "Controle de presença e apuração do limite mínimo de 75%"
        headers = ["Aluno", "Turma", "Disciplina", "Total Aulas", "Presenças", "Faltas", "Justificadas", "Frequência %", "Situação"]
        q = db.query(Matricula).options(
            joinedload(Matricula.aluno),
            joinedload(Matricula.turma),
        )
        if turma_id:
            q = q.filter(Matricula.turma_id == turma_id)
        if aluno_id:
            q = q.filter(Matricula.aluno_id == aluno_id)
        for m in q.all():
            discs = db.query(Disciplina).filter(
                Disciplina.curso_id == m.curso_id,
                Disciplina.serie_id == m.serie_id,
            ).all()
            for d in discs:
                freq = calcular_frequencia_disciplina(db, m, d.id)
                rows.append([
                    m.aluno.nome_completo if m.aluno else "-",
                    m.turma.nome if m.turma else "-",
                    d.nome,
                    freq["total_aulas"],
                    freq["total_presencas"],
                    freq["total_faltas"],
                    freq["total_faltas_justificadas"],
                    f"{freq['percentual_frequencia']:.2f}%",
                    freq["situacao_frequencia"],
                ])

    elif tipo == "pagamentos":
        titulo = "Relatório de Pagamentos"
        subtitulo = "Mensalidades e recebimentos financeiros"
        headers = ["Matrícula", "Aluno", "Ano", "Referência", "Valor (R$)", "Vencimento", "Pagamento", "Forma", "Situação"]
        q = db.query(Mensalidade).options(joinedload(Mensalidade.aluno))
        if aluno_id:
            q = q.filter(Mensalidade.aluno_id == aluno_id)
        if ano_letivo:
            q = q.filter(Mensalidade.ano_referencia == ano_letivo)
        for men in q.order_by(Mensalidade.vencimento.asc()).all():
            rows.append([
                men.aluno.matricula if men.aluno else "-",
                men.aluno.nome_completo if men.aluno else "-",
                men.ano_referencia,
                men.referencia,
                f"{float(men.valor):.2f}",
                men.vencimento.strftime("%d/%m/%Y"),
                men.data_pagamento.strftime("%d/%m/%Y") if men.data_pagamento else "-",
                men.forma_pagamento or "-",
                men.situacao,
            ])

    elif tipo == "inadimplencia":
        titulo = "Relatório de Inadimplência"
        subtitulo = "Parcelas em aberto com vencimento expirado"
        headers = ["Matrícula", "Aluno", "Telefone", "Ano", "Referência", "Valor (R$)", "Vencimento", "Dias Atraso", "Situação"]
        hoje = date.today()
        q = (
            db.query(Mensalidade)
            .options(joinedload(Mensalidade.aluno))
            .filter(Mensalidade.situacao.in_(["Aberto", "Atrasado"]), Mensalidade.vencimento < hoje)
        )
        for men in q.order_by(Mensalidade.vencimento.asc()).all():
            dias = (hoje - men.vencimento).days
            rows.append([
                men.aluno.matricula if men.aluno else "-",
                men.aluno.nome_completo if men.aluno else "-",
                men.aluno.telefone or men.aluno.whatsapp or "-",
                men.ano_referencia,
                men.referencia,
                f"{float(men.valor):.2f}",
                men.vencimento.strftime("%d/%m/%Y"),
                dias,
                men.situacao,
            ])

    elif tipo == "professores":
        titulo = "Relatório de Professores"
        subtitulo = "Corpo docente cadastrado"
        headers = ["ID", "Nome", "CPF", "Formação", "Especialidade", "Telefone", "Email", "Ativo"]
        for p in db.query(Professor).order_by(Professor.nome.asc()).all():
            rows.append([p.id, p.nome, p.cpf, p.formacao, p.especialidade, p.telefone or "-", p.email, "Sim" if p.ativo else "Não"])

    elif tipo == "disciplinas":
        titulo = "Relatório de Disciplinas"
        subtitulo = "Grade curricular por curso e série"
        headers = ["ID", "Curso", "Série", "Sigla", "Disciplina", "Carga Horária", "Tipo", "Status"]
        for d in db.query(Disciplina).options(joinedload(Disciplina.curso), joinedload(Disciplina.serie)).all():
            rows.append([
                d.id,
                d.curso.nome if d.curso else "-",
                d.serie.nome if d.serie else "-",
                d.sigla,
                d.nome,
                f"{d.carga_horaria}h",
                d.tipo,
                d.status,
            ])

    elif tipo == "cursos":
        titulo = "Relatório de Cursos"
        subtitulo = "Cursos técnicos cadastrados"
        headers = ["ID", "Sigla", "Nome", "Duração (Anos)", "Turno", "Carga Horária", "Status"]
        for c in db.query(Curso).order_by(Curso.nome.asc()).all():
            rows.append([c.id, c.sigla, c.nome, c.duracao_anos, c.turno, f"{c.carga_horaria_total}h", c.status])

    else:
        raise ValueError(f"Tipo de relatório inválido: {tipo}")

    ext = "pdf" if formato == "pdf" else "xlsx"
    filename = f"relatorio_{tipo}_{ts}.{ext}"
    output_path = settings.relatorios_dir / filename

    if formato == "pdf":
        _gerar_pdf(instituicao, titulo, subtitulo, headers, rows, output_path)
        media_type = "application/pdf"
    elif formato == "excel":
        _gerar_excel(titulo, headers, rows, output_path)
        media_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    else:
        raise ValueError("Formato deve ser 'pdf' ou 'excel'.")

    return output_path, media_type, filename
