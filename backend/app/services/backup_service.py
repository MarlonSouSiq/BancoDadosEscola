from datetime import date, datetime
from decimal import Decimal
import json
from pathlib import Path
import shutil
import subprocess
from typing import Optional
import zipfile

from sqlalchemy import inspect
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import Base, SessionLocal
from app.models.system import BackupRegistro


def _serialize_value(val):
    if isinstance(val, (datetime, date)):
        return val.isoformat()
    if isinstance(val, Decimal):
        return float(val)
    return val


def executar_backup(db: Session, tipo: str = "Manual", usuario_id: Optional[int] = None) -> BackupRegistro:
    settings.ensure_directories()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    zip_name = f"backup_escola_{timestamp}.zip"
    zip_path = settings.backups_dir / zip_name

    try:
        # Exporta snapshot portável completo em JSON (compatível com PostgreSQL, Supabase e SQLite)
        snapshot = {
            "generated_at": datetime.now().isoformat(),
            "app_version": settings.APP_VERSION,
            "tables": {},
        }
        inspector = inspect(db.bind)
        existing_tables = set(inspector.get_table_names())

        for table in Base.metadata.sorted_tables:
            if table.name not in existing_tables:
                continue
            rows = db.execute(table.select()).mappings().all()
            snapshot["tables"][table.name] = [
                {col: _serialize_value(val) for col, val in row.items()}
                for row in rows
            ]

        json_filename = f"backup_escola_{timestamp}.json"
        sql_filename = None
        sql_temp_path: Optional[Path] = None

        # Se PostgreSQL estiver em uso e pg_dump estiver disponível, gera também dump SQL nativo
        pg_dump_bin = shutil.which("pg_dump") or r"C:\Program Files\PostgreSQL\18\bin\pg_dump.exe"
        norm_url = settings.normalized_database_url
        if (
            not settings.USE_SQLITE_FALLBACK
            and norm_url.startswith("postgresql")
            and Path(pg_dump_bin).exists()
        ):
            clean_url = norm_url.replace("+psycopg2", "")
            sql_temp_path = settings.backups_dir / f"backup_escola_{timestamp}.sql"
            proc = subprocess.run(
                [pg_dump_bin, clean_url, "-f", str(sql_temp_path)],
                capture_output=True,
                text=True,
                timeout=60,
            )
            if proc.returncode == 0 and sql_temp_path.exists():
                sql_filename = sql_temp_path.name
            else:
                if sql_temp_path.exists():
                    sql_temp_path.unlink(missing_ok=True)
                sql_temp_path = None

        with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            zf.writestr(json_filename, json.dumps(snapshot, ensure_ascii=False, indent=2))
            if sql_temp_path and sql_filename:
                zf.write(sql_temp_path, arcname=sql_filename)
                sql_temp_path.unlink(missing_ok=True)

        size_bytes = zip_path.stat().st_size
        registro = BackupRegistro(
            nome_arquivo=zip_name,
            caminho_arquivo=str(zip_path),
            tipo=tipo,
            tamanho_bytes=size_bytes,
            status="Sucesso",
            mensagem="Backup gerado com sucesso" + (" (JSON + pg_dump SQL)" if sql_filename else " (JSON completo)"),
            criado_por_id=usuario_id,
        )
        db.add(registro)
        db.commit()
        db.refresh(registro)
        return registro
    except Exception as exc:
        registro = BackupRegistro(
            nome_arquivo=zip_name,
            caminho_arquivo=str(zip_path),
            tipo=tipo,
            tamanho_bytes=0,
            status="Erro",
            mensagem=str(exc),
            criado_por_id=usuario_id,
        )
        db.add(registro)
        db.commit()
        db.refresh(registro)
        return registro


def tarefa_backup_diario() -> None:
    from app.models.system import ConfiguracaoSistema

    db = SessionLocal()
    try:
        cfg = db.query(ConfiguracaoSistema).filter(ConfiguracaoSistema.chave == "backup_automatico_ativo").first()
        if cfg and cfg.valor.lower() != "true":
            return
        executar_backup(db, tipo="Automatico", usuario_id=None)
    finally:
        db.close()
