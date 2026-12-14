"""
Script para migrar todos os dados do SQLite local (escola_local.db)
para o banco PostgreSQL do Supabase (ou qualquer PostgreSQL remoto).

Uso:
  python scripts/migrar_sqlite_para_supabase.py --target-url "postgresql://postgres.[REF]:[SENHA]@aws-0-sa-east-1.pooler.supabase.com:6543/postgres?sslmode=require"
  ou configurando DATABASE_URL e USE_SQLITE_FALLBACK=false no backend/.env e executando:
  python scripts/migrar_sqlite_para_supabase.py
"""
import argparse
from pathlib import Path
import sys

from sqlalchemy import create_engine, text

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.config import normalize_pg_url, settings
from app.core.database import Base
import app.models  # noqa: F401


def migrar_dados(source_sqlite: Path, target_url: str, limpar_destino: bool = False) -> None:
    if not source_sqlite.exists():
        raise FileNotFoundError(f"Banco SQLite de origem não encontrado: {source_sqlite}")

    norm_target = normalize_pg_url(target_url)
    if norm_target.startswith("sqlite"):
        raise ValueError("A URL de destino deve apontar para PostgreSQL / Supabase.")

    src_engine = create_engine(f"sqlite:///{source_sqlite.as_posix()}")
    dst_engine = create_engine(norm_target, pool_pre_ping=True)

    print("1. Criando/verificando estrutura 3FN no PostgreSQL (Supabase)...")
    Base.metadata.create_all(bind=dst_engine, checkfirst=True)

    with src_engine.connect() as src_conn, dst_engine.begin() as dst_conn:
        if limpar_destino:
            print("2. Limpando tabelas de destino (--force)...")
            for table in reversed(Base.metadata.sorted_tables):
                dst_conn.execute(text(f'TRUNCATE TABLE "{table.name}" RESTART IDENTITY CASCADE'))
        else:
            # Verifica se destino já tem dados principais
            existing_users = dst_conn.execute(text("SELECT COUNT(*) FROM usuarios")).scalar() or 0
            existing_cursos = dst_conn.execute(text("SELECT COUNT(*) FROM cursos")).scalar() or 0
            if existing_users > 0 or existing_cursos > 0:
                raise RuntimeError(
                    "O banco de destino já possui dados (usuarios/cursos). "
                    "Use --force para limpar e reimportar tudo do SQLite."
                )

        print("3. Transferindo registros em ordem referencial (3FN)...")
        resumo = []
        for table in Base.metadata.sorted_tables:
            rows = src_conn.execute(table.select()).mappings().all()
            if rows:
                payload = [dict(r) for r in rows]
                dst_conn.execute(table.insert(), payload)
            resumo.append((table.name, len(rows)))

        print("4. Sincronizando sequences (SERIAL/BIGSERIAL) no PostgreSQL...")
        for table in Base.metadata.sorted_tables:
            if "id" in table.c and table.c.id.autoincrement:
                seq_sql = text(
                    f"""
                    SELECT setval(
                        pg_get_serial_sequence('"{table.name}"', 'id'),
                        COALESCE((SELECT MAX(id) FROM "{table.name}"), 1),
                        (SELECT COUNT(*) > 0 FROM "{table.name}")
                    )
                    """
                )
                try:
                    dst_conn.execute(seq_sql)
                except Exception:
                    pass

        print("\n=== MIGRAÇÃO CONCLUÍDA COM SUCESSO ===")
        for tbl_name, count in resumo:
            if count > 0:
                print(f" - {tbl_name}: {count} registro(s)")


def main() -> None:
    parser = argparse.ArgumentParser(description="Migrar SQLite local para PostgreSQL / Supabase")
    parser.add_argument(
        "--source",
        default=str(settings.database_dir / "escola_local.db"),
        help="Caminho do arquivo SQLite de origem",
    )
    parser.add_argument(
        "--target-url",
        default=settings.DATABASE_URL,
        help="Connection string PostgreSQL do Supabase",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Limpa os dados atuais no destino antes de importar",
    )
    args = parser.parse_args()
    migrar_dados(Path(args.source), args.target_url, limpar_destino=args.force)


if __name__ == "__main__":
    main()
