from contextlib import asynccontextmanager
import logging
from pathlib import Path

from alembic import command
from alembic.config import Config
from apscheduler.schedulers.background import BackgroundScheduler
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.core.config import settings
from app.core.database import Base, SessionLocal, engine
from app.routers import (
    admin,
    alunos,
    auth,
    conteudos,
    cursos,
    dashboard,
    disciplinas,
    financeiro,
    frequencia,
    matriculas,
    notas,
    professores,
    relatorios,
    series,
    turmas,
)
from app.services.backup_service import tarefa_backup_diario
from app.services.seed_service import run_seed

logger = logging.getLogger("escola.startup")
scheduler = BackgroundScheduler()


def run_automatic_migrations() -> None:
    alembic_ini = Path(__file__).resolve().parents[1] / "alembic.ini"
    if settings.AUTO_RUN_MIGRATIONS and alembic_ini.exists():
        try:
            cfg = Config(str(alembic_ini))
            command.upgrade(cfg, "head")
            return
        except Exception as exc:
            logger.warning("Fallback para create_all após falha na migration Alembic: %s", exc)
    Base.metadata.create_all(bind=engine, checkfirst=True)


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings.ensure_directories()
    run_automatic_migrations()
    db = SessionLocal()
    try:
        run_seed(db)
    finally:
        db.close()

    if not scheduler.running:
        scheduler.add_job(
            tarefa_backup_diario,
            trigger="cron",
            hour=2,
            minute=0,
            id="backup_diario_escola",
            replace_existing=True,
        )
        scheduler.start()

    yield

    if scheduler.running:
        scheduler.shutdown(wait=False)


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=(
        "API REST completa para Sistema de Gestão Escolar de Escola Técnica "
        "(14 módulos, 3FN, JWT, RBAC, PDF/Excel, Auditoria e Backup Automático)."
    ),
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

settings.ensure_directories()
app.mount("/uploads", StaticFiles(directory=str(settings.uploads_dir)), name="uploads")

for router_module in (
    auth,
    cursos,
    series,
    turmas,
    alunos,
    matriculas,
    disciplinas,
    conteudos,
    professores,
    notas,
    frequencia,
    financeiro,
    dashboard,
    relatorios,
    admin,
):
    app.include_router(router_module.router)


@app.get("/api/health", tags=["Sistema"])
def health_check():
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "supabase_integrado": settings.supabase_enabled,
    }


_dist_dir = settings.frontend_dist_path
if _dist_dir is not None:
    _assets_dir = _dist_dir / "assets"
    if _assets_dir.exists():
        app.mount("/assets", StaticFiles(directory=str(_assets_dir)), name="frontend-assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    def serve_spa(full_path: str):
        if full_path.startswith(("api/", "uploads/", "docs", "redoc", "openapi.json")):
            raise HTTPException(status_code=404, detail="Not found")
        candidate = _dist_dir / full_path
        if full_path and candidate.is_file():
            return FileResponse(candidate)
        return FileResponse(_dist_dir / "index.html")
