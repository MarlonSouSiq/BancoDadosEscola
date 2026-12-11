-- =============================================================================
-- SCRIPT DE DADOS INICIAIS (SEED) - ESCOLA TÉCNICA
-- Perfis, Permissões, Configurações, Cursos/Séries/Disciplinas/Usuários Demo
-- =============================================================================

-- 1. Perfis do Sistema (Módulo 14)
INSERT INTO perfis (nome, descricao, is_sistema) VALUES
('Administrador', 'Acesso total ao sistema, configurações e backups', TRUE),
('Secretaria', 'Gestão de alunos, matrículas, turmas, documentos e relatórios', TRUE),
('Coordenação', 'Gestão de cursos, séries, disciplinas, conteúdos e acompanhamento acadêmico', TRUE),
('Professor', 'Lançamento de notas, frequência e conteúdos programáticos', TRUE),
('Financeiro', 'Gestão de mensalidades, recebimentos, inadimplência e relatórios financeiros', TRUE),
('Aluno', 'Consulta de boletim, frequência, histórico e mensalidades', TRUE)
ON CONFLICT (nome) DO NOTHING;

-- 2. Permissões granulares por Módulo x Ação
INSERT INTO permissoes (modulo, acao, descricao) VALUES
('dashboard', 'visualizar', 'Visualizar painel de indicadores'),
('cursos', 'visualizar', 'Consultar cursos'),
('cursos', 'criar', 'Cadastrar cursos'),
('cursos', 'editar', 'Editar cursos'),
('cursos', 'excluir', 'Excluir cursos'),
('series', 'visualizar', 'Consultar séries'),
('series', 'criar', 'Cadastrar séries'),
('series', 'editar', 'Editar séries'),
('series', 'excluir', 'Excluir séries'),
('turmas', 'visualizar', 'Consultar turmas'),
('turmas', 'criar', 'Abrir turmas'),
('turmas', 'editar', 'Editar e cancelar turmas'),
('turmas', 'excluir', 'Excluir turmas'),
('alunos', 'visualizar', 'Consultar alunos e documentos'),
('alunos', 'criar', 'Cadastrar alunos'),
('alunos', 'editar', 'Editar alunos e enviar documentos'),
('alunos', 'excluir', 'Excluir alunos'),
('matriculas', 'visualizar', 'Consultar matrículas'),
('matriculas', 'criar', 'Matricular e rematricular alunos'),
('matriculas', 'editar', 'Transferir, trancar e cancelar matrículas'),
('disciplinas', 'visualizar', 'Consultar disciplinas'),
('disciplinas', 'criar', 'Cadastrar disciplinas'),
('disciplinas', 'editar', 'Editar disciplinas'),
('disciplinas', 'excluir', 'Excluir disciplinas'),
('conteudos', 'visualizar', 'Consultar conteúdos programáticos'),
('conteudos', 'criar', 'Inserir conteúdo programático'),
('conteudos', 'editar', 'Editar e versionar conteúdo programático'),
('professores', 'visualizar', 'Consultar professores'),
('professores', 'criar', 'Cadastrar professores'),
('professores', 'editar', 'Editar professores'),
('professores', 'excluir', 'Excluir professores'),
('notas', 'visualizar', 'Visualizar notas e boletins'),
('notas', 'lancar', 'Lançar e calcular notas'),
('notas', 'progredir', 'Executar progressão automática de série'),
('frequencia', 'visualizar', 'Consultar frequência'),
('frequencia', 'lancar', 'Registrar chamadas e frequência'),
('financeiro', 'visualizar', 'Consultar mensalidades e inadimplência'),
('financeiro', 'criar', 'Gerar mensalidades'),
('financeiro', 'receber', 'Registrar pagamentos'),
('financeiro', 'cancelar', 'Cancelar mensalidades'),
('relatorios', 'visualizar', 'Visualizar e exportar relatórios PDF/Excel'),
('usuarios', 'visualizar', 'Consultar usuários e permissões'),
('usuarios', 'gerenciar', 'Criar, editar usuários e gerenciar permissões'),
('auditoria', 'visualizar', 'Consultar logs de auditoria'),
('backups', 'gerenciar', 'Executar e baixar backups'),
('configuracoes', 'gerenciar', 'Alterar configurações do sistema')
ON CONFLICT (modulo, acao) DO NOTHING;

-- 3. Configurações padrão do sistema
INSERT INTO configuracoes_sistema (chave, valor, descricao) VALUES
('nome_instituicao', 'Escola Técnica Estadual Modelo', 'Nome oficial da instituição exibido nos relatórios'),
('cnpj_instituicao', '12.345.678/0001-90', 'CNPJ da escola técnica'),
('endereco_instituicao', 'Av. da Tecnologia, 1000 - Centro', 'Endereço da instituição'),
('telefone_instituicao', '(11) 3000-4000', 'Telefone de contato'),
('nota_minima_aprovacao', '6.0', 'Nota mínima para aprovação sem recuperação'),
('frequencia_minima_percentual', '75.0', 'Percentual mínimo de frequência exigido'),
('backup_automatico_horario', '02:00', 'Horário do backup automático diário'),
('backup_automatico_ativo', 'true', 'Ativa ou desativa o agendamento diário de backup'),
('ano_letivo_atual', '2026', 'Ano letivo padrão selecionado no sistema')
ON CONFLICT (chave) DO NOTHING;
