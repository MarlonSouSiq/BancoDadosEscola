# Guia de Publicação — Supabase + Hostinger (Easypanel)

Este guia descreve os passos para transferir o banco local (`escola_local.db`) para o **Supabase** e publicar a aplicação unificada (Backend FastAPI + Frontend React/MUI) no **Hostinger / Easypanel**.

---

## Parte 1 — Configurar o Supabase e Transferir o Banco de Dados

1. Crie um projeto no **Supabase** (ex: região `South America (São Paulo)`).
2. No painel do Supabase, vá em **Connect / Project Settings → Database** e copie a **Connection String** (Session Pooler ou Direct Connection), no formato:
   ```text
   postgresql://postgres.<REF>:<SUA_SENHA>@aws-0-sa-east-1.pooler.supabase.com:5432/postgres?sslmode=require
   ```
3. No computador local, execute o script de transferência dos dados (cursos, séries, 9 turmas, 111 alunos, matrículas, usuários, permissões e configurações):
   ```powershell
   cd C:\BancoDeDadosEscola\backend
   .venv\Scripts\python.exe scripts\migrar_sqlite_para_supabase.py --target-url "SUA_CONNECTION_STRING_DO_SUPABASE"
   ```
   > Se o banco no Supabase já tiver tabelas/dados de teste e você quiser sobrescrever tudo com o estado exato do SQLite local, adicione `--force`.

4. *(Opcional)* Para replicar uploads de fotos e documentos dos alunos no **Supabase Storage**:
   - Crie um bucket chamado `escola-documentos` em **Storage** no Supabase.
   - Copie `SUPABASE_URL` e `SUPABASE_KEY` (Service Role Key) em **Project Settings → API**.

---

## Parte 2 — Publicar na Hostinger / Easypanel

1. Certifique-se de que as alterações mais recentes estejam no seu repositório GitHub:
   `https://github.com/MarlonSouSiq/BancoDadosEscola.git`
2. No painel do **Easypanel** na sua VPS Hostinger:
   - Crie um projeto (ex: `escola-tecnica`) e adicione um serviço do tipo **App**.
   - Em **Source → GitHub**, selecione:
     - Repositório: `MarlonSouSiq/BancoDadosEscola`
     - Branch: `main`
     - Build Method: **Dockerfile** (arquivo `Dockerfile` na raiz do repositório)
3. Em **Environment** (Variáveis de Ambiente), adicione:
   ```env
   ENVIRONMENT=production
   USE_SQLITE_FALLBACK=false
   AUTO_RUN_MIGRATIONS=true
   SEED_DEMO_DATA=false
   DATABASE_URL=postgresql://postgres.<REF>:<SUA_SENHA>@aws-0-sa-east-1.pooler.supabase.com:5432/postgres?sslmode=require
   SECRET_KEY=gere-uma-chave-forte-unica-para-producao
   BASE_DIR=/app/data
   CORS_ORIGINS=https://seu-dominio-ou-subdominio.com
   SUPABASE_URL=https://<REF>.supabase.co
   SUPABASE_KEY=<SUA_SERVICE_ROLE_KEY>
   SUPABASE_BUCKET=escola-documentos
   ```
4. Em **Mounts / Volumes**, adicione um volume persistente:
   - Mount Path: `/app/data`
   - Isso garante que `uploads/`, `relatorios/`, `backups/` e `logs/` não se percam ao atualizar o container.
5. Em **Domains / Networking**:
   - Porta do container: `8000`
   - Configure seu domínio (ou subdomínio padrão do Easypanel) com HTTPS automático.
6. Clique em **Deploy**.

### Endpoints em Produção
- **Aplicação Web (React + MUI)**: `https://seu-dominio/`
- **Documentação Swagger**: `https://seu-dominio/docs`
- **Healthcheck**: `https://seu-dominio/api/health`
