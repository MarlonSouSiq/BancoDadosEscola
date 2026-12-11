from pathlib import Path
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "Sistema de Gestão Escolar - Escola Técnica"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"

    DATABASE_URL: str = "postgresql+psycopg2://postgres:postgres@localhost:5432/escola_tecnica"
    USE_SQLITE_FALLBACK: bool = False

    SUPABASE_URL: str = ""
    SUPABASE_KEY: str = ""
    SUPABASE_BUCKET: str = "escola-documentos"

    SECRET_KEY: str = "escola-tecnica-jwt-secret-key-2026-dev"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 720

    BASE_DIR: str = r"C:\BancoDeDadosEscola"
    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000"

    AUTO_RUN_MIGRATIONS: bool = True
    SEED_DEMO_DATA: bool = True

    model_config = SettingsConfigDict(
        env_file=str(Path(__file__).resolve().parents[2] / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def base_path(self) -> Path:
        return Path(self.BASE_DIR)

    @property
    def uploads_dir(self) -> Path:
        return self.base_path / "uploads"

    @property
    def relatorios_dir(self) -> Path:
        return self.base_path / "relatorios"

    @property
    def backups_dir(self) -> Path:
        return self.base_path / "backups"

    @property
    def logs_dir(self) -> Path:
        return self.base_path / "logs"

    @property
    def database_dir(self) -> Path:
        return self.base_path / "database"

    @property
    def documentacao_dir(self) -> Path:
        return self.base_path / "documentacao"

    @property
    def cors_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]

    @property
    def supabase_enabled(self) -> bool:
        return bool(self.SUPABASE_URL and self.SUPABASE_KEY)

    def ensure_directories(self) -> None:
        for folder in (
            self.base_path,
            self.base_path / "backend",
            self.base_path / "frontend",
            self.database_dir,
            self.uploads_dir,
            self.uploads_dir / "alunos",
            self.uploads_dir / "fotos",
            self.relatorios_dir,
            self.backups_dir,
            self.logs_dir,
            self.documentacao_dir,
        ):
            folder.mkdir(parents=True, exist_ok=True)


settings = Settings()
settings.ensure_directories()
