# Sistema de Gestão Escolar - Escola Técnica

Sistema completo de Gestão Escolar (14 módulos) com **FastAPI**, **React + Vite + Material UI**, **SQLAlchemy**, **Alembic**, **JWT + RBAC**, **Relatórios PDF/Excel**, **Auditoria**, **Backup Automático Diário** e compatibilidade com **PostgreSQL Local / Supabase**.

## Estrutura Local
- `C:\BancoDeDadosEscola\backend` — API REST FastAPI + Swagger (`/docs`)
- `C:\BancoDeDadosEscola\frontend` — Interface React + Material UI responsiva
- `C:\BancoDeDadosEscola\database` — Scripts SQL 3FN completos (`01_schema_3fn.sql`, `02_seed_inicial.sql`, `03_views_e_funcoes.sql`)
- `C:\BancoDeDadosEscola\uploads` — Documentos e fotos de alunos
- `C:\BancoDeDadosEscola\relatorios` — Relatórios gerados em PDF e Excel
- `C:\BancoDeDadosEscola\backups` — Backups automáticos e manuais
- `C:\BancoDeDadosEscola\logs` — Logs de auditoria
- `C:\BancoDeDadosEscola\documentacao` — Documentação técnica

## Como Executar Localmente
1. **Backend**: Execute `iniciar_backend.bat` (ou dentro de `backend`: `.venv\Scripts\uvicorn app.main:app --reload --port 8000`).
   - Documentação Swagger: `http://localhost:8000/docs`
2. **Frontend**: Execute `iniciar_frontend.bat` (ou dentro de `frontend`: `npm run dev`).
   - Sistema Web: `http://localhost:5173`
3. **Banco de Dados PostgreSQL / Supabase**:
   - Edite `backend\.env` definindo `USE_SQLITE_FALLBACK="false"` e sua `DATABASE_URL` do PostgreSQL local ou Supabase.

## Credenciais Iniciais
- **Administrador**: `admin` / `admin123`
- **Professor (Demo)**: `carlos.prof` / `prof123`
