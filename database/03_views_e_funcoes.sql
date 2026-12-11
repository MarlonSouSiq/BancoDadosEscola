-- =============================================================================
-- VIEWS E CONSULTAS ANALÍTICAS (3FN) - ESCOLA TÉCNICA
-- =============================================================================

-- View consolidada de Frequência por Matrícula e Disciplina
CREATE OR REPLACE VIEW vw_frequencia_resumo AS
SELECT
    m.id AS matricula_id,
    m.aluno_id,
    a.matricula AS numero_matricula,
    a.nome_completo AS aluno_nome,
    m.turma_id,
    t.nome AS turma_nome,
    d.id AS disciplina_id,
    d.nome AS disciplina_nome,
    COALESCE(SUM(au.quantidade_aulas), 0) AS total_aulas,
    COALESCE(SUM(CASE WHEN f.situacao = 'Presença' THEN au.quantidade_aulas ELSE 0 END), 0) AS total_presencas,
    COALESCE(SUM(CASE WHEN f.situacao = 'Falta' THEN au.quantidade_aulas ELSE 0 END), 0) AS total_faltas,
    COALESCE(SUM(CASE WHEN f.situacao = 'Falta Justificada' THEN au.quantidade_aulas ELSE 0 END), 0) AS total_faltas_justificadas,
    CASE
        WHEN COALESCE(SUM(au.quantidade_aulas), 0) = 0 THEN 100.00
        ELSE ROUND(
            (
                COALESCE(SUM(CASE WHEN f.situacao IN ('Presença', 'Falta Justificada') THEN au.quantidade_aulas ELSE 0 END), 0)::NUMERIC
                / SUM(au.quantidade_aulas)::NUMERIC
            ) * 100,
            2
        )
    END AS percentual_frequencia
FROM matriculas m
JOIN alunos a ON a.id = m.aluno_id
JOIN turmas t ON t.id = m.turma_id
JOIN disciplinas d ON d.curso_id = m.curso_id AND d.serie_id = m.serie_id
LEFT JOIN aulas au ON au.turma_id = m.turma_id AND au.disciplina_id = d.id
LEFT JOIN frequencias f ON f.aula_id = au.id AND f.matricula_id = m.id
GROUP BY m.id, m.aluno_id, a.matricula, a.nome_completo, m.turma_id, t.nome, d.id, d.nome;

-- View consolidada de Inadimplência
CREATE OR REPLACE VIEW vw_inadimplencia AS
SELECT
    men.id AS mensalidade_id,
    a.id AS aluno_id,
    a.matricula,
    a.nome_completo AS aluno_nome,
    a.telefone,
    a.whatsapp,
    a.email,
    men.ano_referencia,
    men.referencia,
    men.valor,
    men.vencimento,
    (CURRENT_DATE - men.vencimento) AS dias_atraso,
    men.situacao
FROM mensalidades men
JOIN alunos a ON a.id = men.aluno_id
WHERE men.situacao IN ('Aberto', 'Atrasado')
  AND men.vencimento < CURRENT_DATE;
