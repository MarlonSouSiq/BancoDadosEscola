# Documentação Técnica — Sistema de Gestão Escolar (Escola Técnica)

## 1. Estrutura Local de Diretórios
Ao iniciar o backend FastAPI, toda a estrutura em `C:\BancoDeDadosEscola` é garantida automaticamente:
- `backend/`: API REST FastAPI, modelos SQLAlchemy, Alembic migrations, serviços de cálculo, PDF/Excel e testes.
- `frontend/`: Aplicação SPA responsiva em React + Vite + Material UI (MUI).
- `database/`: Scripts SQL completos em 3ª Forma Normal (`01_schema_3fn.sql`, `02_seed_inicial.sql`, `03_views_e_funcoes.sql`).
- `uploads/`: Fotos e documentos enviados por aluno (`uploads/alunos/<matricula>/` e `uploads/fotos/`).
- `relatorios/`: Relatórios PDF e Excel gerados pelo Módulo 13.
- `backups/`: Arquivos `.zip` de backups diários automáticos (02:00) e manuais (JSON completo + `pg_dump` SQL quando PostgreSQL ativo).
- `logs/`: Logs rotativos de auditoria (`audit.log`) espelhando a tabela `audit_logs`.
- `documentacao/`: Documentação técnica do projeto.

## 2. Normalização do Banco de Dados (3FN)
O modelo relacional elimina dependências transitivas e grupos repetitivos:
- `enderecos` separada de `alunos` (1:1 / N:1 opcional).
- `responsaveis` separada de `alunos` através da tabela associativa `aluno_responsaveis` (`Pai`, `Mãe`, `Responsável Financeiro`).
- `perfis`, `permissoes` e `perfil_permissoes` implementam RBAC granular por módulo e ação.
- `conteudos_programaticos` e `conteudos_programaticos_versoes` preservam histórico completo de versões.
- `aulas` e `frequencias` normalizam o registro por data/disciplina/turma e presença por matrícula.

## 3. Regras Acadêmicas Implementadas
- **Recuperação Bimestral (B1 a B4)**: Se `nota_bX < 6.0` e `recuperacao_bX` informada, `nota_final_bX = max(nota_bX, recuperacao_bX)`.
- **Nota do Ano**: `(nota_final_b1 + nota_final_b2 + nota_final_b3 + nota_final_b4) / 4`.
- **Recuperação Final**: Se `nota_ano < 6.0` e `recuperacao_final` informada, `nota_final_ano = max(nota_ano, recuperacao_final)`.
- **Frequência Mínima**: 75%. Abaixo de 75% resulta em `Reprovado por Falta`.
- **Progressão Automática**: `1º Ano -> 2º Ano -> 3º Ano -> CURSO FINALIZADO` (atualiza status do aluno para `Formado`).

## 4. Publicação em Nuvem (Supabase)
1. Crie um projeto no Supabase e execute `database/01_schema_3fn.sql`, `02_seed_inicial.sql` e `03_views_e_funcoes.sql` (ou deixe as migrations automáticas do Alembic criarem as tabelas).
2. No `backend/.env`, defina:
   - `USE_SQLITE_FALLBACK="false"`
   - `DATABASE_URL="postgresql+psycopg2://postgres.<ref>:<senha>@aws-0-sa-east-1.pooler.supabase.com:6543/postgres?sslmode=require"`
   - `SUPABASE_URL` e `SUPABASE_KEY` para replicar uploads de documentos no Supabase Storage.
