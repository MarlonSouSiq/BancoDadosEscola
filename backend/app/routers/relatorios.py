from typing import Literal, Optional

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.core.audit import register_audit
from app.core.database import get_db
from app.core.security import require_permission
from app.models.auth import Usuario
from app.services.report_service import gerar_relatorio

router = APIRouter(prefix="/api/relatorios", tags=["Módulo 13 - Relatórios PDF e Excel"])

TipoRelatorio = Literal[
    "alunos_por_turma",
    "boletim",
    "historico",
    "frequencia",
    "pagamentos",
    "inadimplencia",
    "professores",
    "disciplinas",
    "cursos",
]


@router.get("/{tipo}/{formato}", summary="Gerar e baixar relatório em PDF ou Excel")
def exportar_relatorio(
    tipo: TipoRelatorio,
    formato: Literal["pdf", "excel"],
    request: Request,
    turma_id: Optional[int] = None,
    aluno_id: Optional[int] = None,
    ano_letivo: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permission("relatorios", "visualizar")),
):
    try:
        output_path, media_type, filename = gerar_relatorio(
            db,
            tipo=tipo,
            formato=formato,
            turma_id=turma_id,
            aluno_id=aluno_id,
            ano_letivo=ano_letivo,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    register_audit(
        db,
        usuario=current_user,
        modulo="relatorios",
        acao=f"exportar_{formato}",
        entidade="Relatorio",
        detalhes={"tipo": tipo, "arquivo": filename},
        request=request,
    )
    return FileResponse(path=output_path, media_type=media_type, filename=filename)
