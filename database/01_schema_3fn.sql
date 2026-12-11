-- =============================================================================
-- SISTEMA DE GESTÃO ESCOLAR PARA ESCOLA TÉCNICA
-- Script SQL Completo - Banco de Dados Normalizado em 3ª Forma Normal (3FN)
-- Compatível com PostgreSQL 15+ e Supabase
-- =============================================================================

CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- =============================================================================
-- FUNÇÃO UTILITÁRIA PARA ATUALIZAÇÃO AUTOMÁTICA DE updated_at
-- =============================================================================
CREATE OR REPLACE FUNCTION fn_set_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- =============================================================================
-- MÓDULO 14 - USUÁRIOS, PERFIS E PERMISSÕES (3FN)
-- =============================================================================

CREATE TABLE IF NOT EXISTS perfis (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(60) NOT NULL UNIQUE,
    descricao VARCHAR(255),
    is_sistema BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS permissoes (
    id SERIAL PRIMARY KEY,
    modulo VARCHAR(60) NOT NULL,
    acao VARCHAR(40) NOT NULL,
    descricao VARCHAR(255),
    CONSTRAINT uq_permissoes_modulo_acao UNIQUE (modulo, acao)
);

CREATE TABLE IF NOT EXISTS perfil_permissoes (
    perfil_id INTEGER NOT NULL REFERENCES perfis(id) ON DELETE CASCADE,
    permissao_id INTEGER NOT NULL REFERENCES permissoes(id) ON DELETE CASCADE,
    permitido BOOLEAN NOT NULL DEFAULT TRUE,
    PRIMARY KEY (perfil_id, permissao_id)
);

CREATE TABLE IF NOT EXISTS usuarios (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(150) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    username VARCHAR(80) NOT NULL UNIQUE,
    senha_hash VARCHAR(255) NOT NULL,
    perfil_id INTEGER NOT NULL REFERENCES perfis(id),
    ativo BOOLEAN NOT NULL DEFAULT TRUE,
    ultimo_login TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- =============================================================================
-- MÓDULO 1, 2 e 3 - CURSOS, SÉRIES E TURMAS
-- =============================================================================

CREATE TABLE IF NOT EXISTS cursos (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(150) NOT NULL,
    sigla VARCHAR(20) NOT NULL UNIQUE,
    descricao TEXT,
    duracao_anos INTEGER NOT NULL DEFAULT 3 CHECK (duracao_anos BETWEEN 1 AND 10),
    turno VARCHAR(20) NOT NULL CHECK (turno IN ('Manhã', 'Tarde', 'Noite', 'Integral')),
    carga_horaria_total INTEGER NOT NULL CHECK (carga_horaria_total > 0),
    status VARCHAR(20) NOT NULL DEFAULT 'Ativo' CHECK (status IN ('Ativo', 'Inativo')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS series (
    id SERIAL PRIMARY KEY,
    curso_id INTEGER NOT NULL REFERENCES cursos(id) ON DELETE CASCADE,
    nome VARCHAR(80) NOT NULL,
    ordem INTEGER NOT NULL CHECK (ordem > 0),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_series_curso_ordem UNIQUE (curso_id, ordem),
    CONSTRAINT uq_series_curso_nome UNIQUE (curso_id, nome)
);

CREATE TABLE IF NOT EXISTS turmas (
    id SERIAL PRIMARY KEY,
    curso_id INTEGER NOT NULL REFERENCES cursos(id) ON DELETE RESTRICT,
    serie_id INTEGER NOT NULL REFERENCES series(id) ON DELETE RESTRICT,
    ano_letivo INTEGER NOT NULL CHECK (ano_letivo BETWEEN 2000 AND 2100),
    nome VARCHAR(60) NOT NULL UNIQUE,
    turno VARCHAR(20) NOT NULL CHECK (turno IN ('Manhã', 'Tarde', 'Noite', 'Integral')),
    max_alunos INTEGER NOT NULL DEFAULT 40 CHECK (max_alunos > 0),
    status VARCHAR(20) NOT NULL DEFAULT 'Aberta' CHECK (status IN ('Aberta', 'Encerrada', 'Cancelada')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- =============================================================================
-- MÓDULO 4 - ENDEREÇOS, RESPONSÁVEIS, ALUNOS E DOCUMENTOS (3FN)
-- =============================================================================

CREATE TABLE IF NOT EXISTS enderecos (
    id SERIAL PRIMARY KEY,
    cep VARCHAR(10),
    logradouro VARCHAR(200),
    numero VARCHAR(20),
    complemento VARCHAR(100),
    bairro VARCHAR(100),
    cidade VARCHAR(100),
    estado CHAR(2),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS responsaveis (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(150) NOT NULL,
    cpf VARCHAR(14),
    telefone VARCHAR(25),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS alunos (
    id SERIAL PRIMARY KEY,
    matricula VARCHAR(30) NOT NULL UNIQUE,
    nome_completo VARCHAR(150) NOT NULL,
    nome_social VARCHAR(150),
    cpf VARCHAR(14) NOT NULL UNIQUE,
    rg VARCHAR(30),
    sexo VARCHAR(20) CHECK (sexo IN ('Masculino', 'Feminino', 'Outro', 'Não informado')),
    data_nascimento DATE NOT NULL,
    foto_path VARCHAR(500),
    telefone VARCHAR(25),
    whatsapp VARCHAR(25),
    email VARCHAR(150),
    endereco_id INTEGER REFERENCES enderecos(id) ON DELETE SET NULL,
    turma_ingresso_id INTEGER REFERENCES turmas(id) ON DELETE SET NULL,
    data_matricula DATE NOT NULL DEFAULT CURRENT_DATE,
    status VARCHAR(20) NOT NULL DEFAULT 'Matriculado'
        CHECK (status IN ('Matriculado', 'Transferido', 'Trancado', 'Evadido', 'Formado')),
    usuario_id INTEGER UNIQUE REFERENCES usuarios(id) ON DELETE SET NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS aluno_responsaveis (
    id SERIAL PRIMARY KEY,
    aluno_id INTEGER NOT NULL REFERENCES alunos(id) ON DELETE CASCADE,
    responsavel_id INTEGER NOT NULL REFERENCES responsaveis(id) ON DELETE CASCADE,
    tipo_vinculo VARCHAR(30) NOT NULL CHECK (tipo_vinculo IN ('Pai', 'Mãe', 'Responsável Financeiro')),
    CONSTRAINT uq_aluno_responsavel_tipo UNIQUE (aluno_id, tipo_vinculo)
);

CREATE TABLE IF NOT EXISTS aluno_documentos (
    id SERIAL PRIMARY KEY,
    aluno_id INTEGER NOT NULL REFERENCES alunos(id) ON DELETE CASCADE,
    tipo_documento VARCHAR(80) NOT NULL,
    nome_arquivo VARCHAR(255) NOT NULL,
    caminho_arquivo VARCHAR(500) NOT NULL,
    mime_type VARCHAR(120),
    tamanho_bytes BIGINT,
    enviado_por_id INTEGER REFERENCES usuarios(id) ON DELETE SET NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- =============================================================================
-- MÓDULO 5 - MATRÍCULAS (HISTÓRICO ESCOLAR)
-- =============================================================================

CREATE TABLE IF NOT EXISTS matriculas (
    id SERIAL PRIMARY KEY,
    aluno_id INTEGER NOT NULL REFERENCES alunos(id) ON DELETE CASCADE,
    curso_id INTEGER NOT NULL REFERENCES cursos(id) ON DELETE RESTRICT,
    serie_id INTEGER NOT NULL REFERENCES series(id) ON DELETE RESTRICT,
    turma_id INTEGER NOT NULL REFERENCES turmas(id) ON DELETE RESTRICT,
    ano_letivo INTEGER NOT NULL CHECK (ano_letivo BETWEEN 2000 AND 2100),
    data_matricula DATE NOT NULL DEFAULT CURRENT_DATE,
    status VARCHAR(30) NOT NULL DEFAULT 'Ativa'
        CHECK (status IN ('Ativa', 'Rematriculada', 'Transferida', 'Trancada', 'Cancelada', 'Concluida', 'Reprovada')),
    situacao_final VARCHAR(40)
        CHECK (situacao_final IN ('Cursando', 'Aprovado', 'Reprovado', 'Reprovado por Falta', 'Curso Finalizado')),
    observacoes TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_matricula_aluno_turma UNIQUE (aluno_id, turma_id)
);

-- =============================================================================
-- MÓDULO 6, 7 e 8 - DISCIPLINAS, CONTEÚDO PROGRAMÁTICO E PROFESSORES
-- =============================================================================

CREATE TABLE IF NOT EXISTS disciplinas (
    id SERIAL PRIMARY KEY,
    curso_id INTEGER NOT NULL REFERENCES cursos(id) ON DELETE CASCADE,
    serie_id INTEGER NOT NULL REFERENCES series(id) ON DELETE CASCADE,
    nome VARCHAR(150) NOT NULL,
    sigla VARCHAR(20) NOT NULL,
    carga_horaria INTEGER NOT NULL CHECK (carga_horaria > 0),
    tipo VARCHAR(30) NOT NULL CHECK (tipo IN ('Técnica', 'Núcleo Comum')),
    status VARCHAR(20) NOT NULL DEFAULT 'Ativa' CHECK (status IN ('Ativa', 'Inativa')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_disciplina_curso_serie_sigla UNIQUE (curso_id, serie_id, sigla)
);

CREATE TABLE IF NOT EXISTS professores (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(150) NOT NULL,
    cpf VARCHAR(14) NOT NULL UNIQUE,
    formacao VARCHAR(150) NOT NULL,
    telefone VARCHAR(25),
    email VARCHAR(150) NOT NULL UNIQUE,
    especialidade VARCHAR(150) NOT NULL,
    ativo BOOLEAN NOT NULL DEFAULT TRUE,
    usuario_id INTEGER UNIQUE REFERENCES usuarios(id) ON DELETE SET NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS turma_disciplinas (
    id SERIAL PRIMARY KEY,
    turma_id INTEGER NOT NULL REFERENCES turmas(id) ON DELETE CASCADE,
    disciplina_id INTEGER NOT NULL REFERENCES disciplinas(id) ON DELETE CASCADE,
    professor_id INTEGER REFERENCES professores(id) ON DELETE SET NULL,
    CONSTRAINT uq_turma_disciplina UNIQUE (turma_id, disciplina_id)
);

CREATE TABLE IF NOT EXISTS conteudos_programaticos (
    id SERIAL PRIMARY KEY,
    disciplina_id INTEGER NOT NULL REFERENCES disciplinas(id) ON DELETE CASCADE,
    ano_letivo INTEGER NOT NULL CHECK (ano_letivo BETWEEN 2000 AND 2100),
    versao_atual INTEGER NOT NULL DEFAULT 1,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_conteudo_disciplina_ano UNIQUE (disciplina_id, ano_letivo)
);

CREATE TABLE IF NOT EXISTS conteudos_programaticos_versoes (
    id SERIAL PRIMARY KEY,
    conteudo_id INTEGER NOT NULL REFERENCES conteudos_programaticos(id) ON DELETE CASCADE,
    versao INTEGER NOT NULL CHECK (versao > 0),
    conteudo_programatico TEXT NOT NULL,
    objetivos TEXT NOT NULL,
    competencias TEXT NOT NULL,
    habilidades TEXT NOT NULL,
    criado_por_id INTEGER REFERENCES usuarios(id) ON DELETE SET NULL,
    justificativa_alteracao VARCHAR(255),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_conteudo_versao UNIQUE (conteudo_id, versao)
);

-- =============================================================================
-- MÓDULO 9 - LANÇAMENTO DE NOTAS
-- =============================================================================

CREATE TABLE IF NOT EXISTS notas (
    id SERIAL PRIMARY KEY,
    matricula_id INTEGER NOT NULL REFERENCES matriculas(id) ON DELETE CASCADE,
    disciplina_id INTEGER NOT NULL REFERENCES disciplinas(id) ON DELETE CASCADE,
    nota_b1 NUMERIC(4, 2) CHECK (nota_b1 BETWEEN 0 AND 10),
    recuperacao_b1 NUMERIC(4, 2) CHECK (recuperacao_b1 BETWEEN 0 AND 10),
    nota_final_b1 NUMERIC(4, 2) CHECK (nota_final_b1 BETWEEN 0 AND 10),
    nota_b2 NUMERIC(4, 2) CHECK (nota_b2 BETWEEN 0 AND 10),
    recuperacao_b2 NUMERIC(4, 2) CHECK (recuperacao_b2 BETWEEN 0 AND 10),
    nota_final_b2 NUMERIC(4, 2) CHECK (nota_final_b2 BETWEEN 0 AND 10),
    nota_b3 NUMERIC(4, 2) CHECK (nota_b3 BETWEEN 0 AND 10),
    recuperacao_b3 NUMERIC(4, 2) CHECK (recuperacao_b3 BETWEEN 0 AND 10),
    nota_final_b3 NUMERIC(4, 2) CHECK (nota_final_b3 BETWEEN 0 AND 10),
    nota_b4 NUMERIC(4, 2) CHECK (nota_b4 BETWEEN 0 AND 10),
    recuperacao_b4 NUMERIC(4, 2) CHECK (recuperacao_b4 BETWEEN 0 AND 10),
    nota_final_b4 NUMERIC(4, 2) CHECK (nota_final_b4 BETWEEN 0 AND 10),
    nota_ano NUMERIC(4, 2) CHECK (nota_ano BETWEEN 0 AND 10),
    recuperacao_final NUMERIC(4, 2) CHECK (recuperacao_final BETWEEN 0 AND 10),
    nota_final_ano NUMERIC(4, 2) CHECK (nota_final_ano BETWEEN 0 AND 10),
    resultado_final VARCHAR(30) DEFAULT 'CURSANDO'
        CHECK (resultado_final IN ('CURSANDO', 'APROVADO', 'REPROVADO', 'REPROVADO POR FALTA')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_nota_matricula_disciplina UNIQUE (matricula_id, disciplina_id)
);

-- =============================================================================
-- MÓDULO 10 - FREQUÊNCIA
-- =============================================================================

CREATE TABLE IF NOT EXISTS aulas (
    id SERIAL PRIMARY KEY,
    turma_id INTEGER NOT NULL REFERENCES turmas(id) ON DELETE CASCADE,
    disciplina_id INTEGER NOT NULL REFERENCES disciplinas(id) ON DELETE CASCADE,
    professor_id INTEGER REFERENCES professores(id) ON DELETE SET NULL,
    data_aula DATE NOT NULL,
    quantidade_aulas INTEGER NOT NULL DEFAULT 1 CHECK (quantidade_aulas BETWEEN 1 AND 10),
    conteudo_ministrado VARCHAR(255),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_aula_turma_disciplina_data UNIQUE (turma_id, disciplina_id, data_aula)
);

CREATE TABLE IF NOT EXISTS frequencias (
    id SERIAL PRIMARY KEY,
    aula_id INTEGER NOT NULL REFERENCES aulas(id) ON DELETE CASCADE,
    matricula_id INTEGER NOT NULL REFERENCES matriculas(id) ON DELETE CASCADE,
    situacao VARCHAR(25) NOT NULL CHECK (situacao IN ('Presença', 'Falta', 'Falta Justificada')),
    observacao VARCHAR(255),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_frequencia_aula_matricula UNIQUE (aula_id, matricula_id)
);

CREATE TABLE IF NOT EXISTS frequencias_mensais (
    id SERIAL PRIMARY KEY,
    turma_id INTEGER NOT NULL REFERENCES turmas(id) ON DELETE CASCADE,
    disciplina_id INTEGER NOT NULL REFERENCES disciplinas(id) ON DELETE CASCADE,
    matricula_id INTEGER NOT NULL REFERENCES matriculas(id) ON DELETE CASCADE,
    professor_id INTEGER REFERENCES professores(id) ON DELETE SET NULL,
    ano_letivo INTEGER NOT NULL CHECK (ano_letivo BETWEEN 2000 AND 2100),
    mes INTEGER NOT NULL CHECK (mes BETWEEN 1 AND 12),
    aulas_dadas INTEGER NOT NULL DEFAULT 20 CHECK (aulas_dadas >= 0),
    faltas INTEGER NOT NULL DEFAULT 0 CHECK (faltas >= 0),
    faltas_justificadas INTEGER NOT NULL DEFAULT 0 CHECK (faltas_justificadas >= 0),
    observacao VARCHAR(255),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_freq_mensal_mat_disc_ano_mes UNIQUE (matricula_id, disciplina_id, ano_letivo, mes)
);

-- =============================================================================
-- MÓDULO 11 - FINANCEIRO (MENSALIDADES)
-- =============================================================================

CREATE TABLE IF NOT EXISTS mensalidades (
    id SERIAL PRIMARY KEY,
    aluno_id INTEGER NOT NULL REFERENCES alunos(id) ON DELETE CASCADE,
    matricula_id INTEGER REFERENCES matriculas(id) ON DELETE SET NULL,
    ano_referencia INTEGER NOT NULL CHECK (ano_referencia BETWEEN 2000 AND 2100),
    referencia VARCHAR(20) NOT NULL CHECK (
        referencia IN (
            'Matrícula', 'Janeiro', 'Fevereiro', 'Março', 'Abril', 'Maio', 'Junho',
            'Julho', 'Agosto', 'Setembro', 'Outubro', 'Novembro', 'Dezembro'
        )
    ),
    valor NUMERIC(10, 2) NOT NULL CHECK (valor >= 0),
    valor_pago NUMERIC(10, 2) CHECK (valor_pago >= 0),
    vencimento DATE NOT NULL,
    data_pagamento DATE,
    forma_pagamento VARCHAR(40) CHECK (
        forma_pagamento IN ('PIX', 'Boleto', 'Cartão de Crédito', 'Cartão de Débito', 'Dinheiro', 'Transferência')
    ),
    situacao VARCHAR(20) NOT NULL DEFAULT 'Aberto' CHECK (situacao IN ('Pago', 'Aberto', 'Atrasado', 'Cancelado')),
    observacoes VARCHAR(255),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_mensalidade_aluno_ano_ref UNIQUE (aluno_id, ano_referencia, referencia)
);

-- =============================================================================
-- REQUISITOS EXTRAS - AUDITORIA, BACKUPS E CONFIGURAÇÕES DO SISTEMA
-- =============================================================================

CREATE TABLE IF NOT EXISTS audit_logs (
    id BIGSERIAL PRIMARY KEY,
    usuario_id INTEGER REFERENCES usuarios(id) ON DELETE SET NULL,
    usuario_nome VARCHAR(150),
    modulo VARCHAR(60) NOT NULL,
    acao VARCHAR(60) NOT NULL,
    entidade VARCHAR(80),
    entidade_id VARCHAR(60),
    detalhes JSONB,
    ip_address VARCHAR(60),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS backup_registros (
    id SERIAL PRIMARY KEY,
    nome_arquivo VARCHAR(255) NOT NULL,
    caminho_arquivo VARCHAR(500) NOT NULL,
    tipo VARCHAR(30) NOT NULL CHECK (tipo IN ('Automatico', 'Manual')),
    tamanho_bytes BIGINT,
    status VARCHAR(20) NOT NULL CHECK (status IN ('Sucesso', 'Erro')),
    mensagem TEXT,
    criado_por_id INTEGER REFERENCES usuarios(id) ON DELETE SET NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS configuracoes_sistema (
    chave VARCHAR(100) PRIMARY KEY,
    valor TEXT NOT NULL,
    descricao VARCHAR(255),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- =============================================================================
-- ÍNDICES PARA DESEMPENHO
-- =============================================================================

CREATE INDEX IF NOT EXISTS idx_series_curso ON series(curso_id);
CREATE INDEX IF NOT EXISTS idx_turmas_curso_serie_ano ON turmas(curso_id, serie_id, ano_letivo);
CREATE INDEX IF NOT EXISTS idx_alunos_nome ON alunos(nome_completo);
CREATE INDEX IF NOT EXISTS idx_alunos_status ON alunos(status);
CREATE INDEX IF NOT EXISTS idx_matriculas_aluno ON matriculas(aluno_id);
CREATE INDEX IF NOT EXISTS idx_matriculas_turma ON matriculas(turma_id);
CREATE INDEX IF NOT EXISTS idx_disciplinas_curso_serie ON disciplinas(curso_id, serie_id);
CREATE INDEX IF NOT EXISTS idx_notas_matricula ON notas(matricula_id);
CREATE INDEX IF NOT EXISTS idx_aulas_turma_disc ON aulas(turma_id, disciplina_id);
CREATE INDEX IF NOT EXISTS idx_frequencias_matricula ON frequencias(matricula_id);
CREATE INDEX IF NOT EXISTS idx_freq_mensais_turma_disc_ano_mes ON frequencias_mensais(turma_id, disciplina_id, ano_letivo, mes);
CREATE INDEX IF NOT EXISTS idx_freq_mensais_matricula ON frequencias_mensais(matricula_id);
CREATE INDEX IF NOT EXISTS idx_mensalidades_aluno_sit ON mensalidades(aluno_id, situacao);
CREATE INDEX IF NOT EXISTS idx_mensalidades_vencimento ON mensalidades(vencimento);
CREATE INDEX IF NOT EXISTS idx_audit_logs_created_at ON audit_logs(created_at DESC);

-- =============================================================================
-- TRIGGERS updated_at
-- =============================================================================

DO $$
DECLARE
    tbl TEXT;
BEGIN
    FOREACH tbl IN ARRAY ARRAY[
        'perfis', 'usuarios', 'cursos', 'series', 'turmas', 'enderecos',
        'responsaveis', 'alunos', 'matriculas', 'disciplinas', 'professores',
        'conteudos_programaticos', 'notas', 'aulas', 'frequencias', 'frequencias_mensais',
        'mensalidades', 'configuracoes_sistema'
    ] LOOP
        EXECUTE format('DROP TRIGGER IF EXISTS trg_%I_updated_at ON %I', tbl, tbl);
        EXECUTE format(
            'CREATE TRIGGER trg_%I_updated_at BEFORE UPDATE ON %I FOR EACH ROW EXECUTE FUNCTION fn_set_updated_at()',
            tbl, tbl
        );
    END LOOP;
END $$;
