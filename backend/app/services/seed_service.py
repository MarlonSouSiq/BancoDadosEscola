from datetime import date, timedelta
from decimal import Decimal

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import hash_password
from app.models.academic import (
    ConteudoProgramatico,
    ConteudoProgramaticoVersao,
    Curso,
    Disciplina,
    Professor,
    Serie,
    Turma,
    TurmaDisciplina,
)
from app.models.auth import Perfil, PerfilPermissao, Permissao, Usuario
from app.models.financial import Mensalidade
from app.models.grading import Aula, Frequencia, Nota
from app.models.student import Aluno, AlunoResponsavel, Endereco, Matricula, Responsavel
from app.models.system import ConfiguracaoSistema


PERFIS_PADRAO = [
    ("Administrador", "Acesso total ao sistema, configurações e backups"),
    ("Secretaria", "Gestão de alunos, matrículas, turmas, documentos e relatórios"),
    ("Coordenação", "Gestão de cursos, séries, disciplinas, conteúdos e acompanhamento acadêmico"),
    ("Professor", "Lançamento de notas, frequência e conteúdos programáticos"),
    ("Financeiro", "Gestão de mensalidades, recebimentos, inadimplência e relatórios financeiros"),
    ("Aluno", "Consulta de boletim, frequência, histórico e mensalidades"),
]

PERMISSOES_PADRAO = [
    ("dashboard", "visualizar", "Visualizar painel de indicadores"),
    ("cursos", "visualizar", "Consultar cursos"),
    ("cursos", "criar", "Cadastrar cursos"),
    ("cursos", "editar", "Editar cursos"),
    ("cursos", "excluir", "Excluir cursos"),
    ("series", "visualizar", "Consultar séries"),
    ("series", "criar", "Cadastrar séries"),
    ("series", "editar", "Editar séries"),
    ("series", "excluir", "Excluir séries"),
    ("turmas", "visualizar", "Consultar turmas"),
    ("turmas", "criar", "Abrir turmas"),
    ("turmas", "editar", "Editar e cancelar turmas"),
    ("turmas", "excluir", "Excluir turmas"),
    ("alunos", "visualizar", "Consultar alunos e documentos"),
    ("alunos", "criar", "Cadastrar alunos"),
    ("alunos", "editar", "Editar alunos e enviar documentos"),
    ("alunos", "excluir", "Excluir alunos"),
    ("matriculas", "visualizar", "Consultar matrículas"),
    ("matriculas", "criar", "Matricular e rematricular alunos"),
    ("matriculas", "editar", "Transferir, trancar e cancelar matrículas"),
    ("disciplinas", "visualizar", "Consultar disciplinas"),
    ("disciplinas", "criar", "Cadastrar disciplinas"),
    ("disciplinas", "editar", "Editar disciplinas"),
    ("disciplinas", "excluir", "Excluir disciplinas"),
    ("conteudos", "visualizar", "Consultar conteúdos programáticos"),
    ("conteudos", "criar", "Inserir conteúdo programático"),
    ("conteudos", "editar", "Editar e versionar conteúdo programático"),
    ("professores", "visualizar", "Consultar professores"),
    ("professores", "criar", "Cadastrar professores"),
    ("professores", "editar", "Editar professores"),
    ("professores", "excluir", "Excluir professores"),
    ("notas", "visualizar", "Visualizar notas e boletins"),
    ("notas", "lancar", "Lançar e calcular notas"),
    ("notas", "progredir", "Executar progressão automática de série"),
    ("frequencia", "visualizar", "Consultar frequência"),
    ("frequencia", "lancar", "Registrar chamadas e frequência"),
    ("financeiro", "visualizar", "Consultar mensalidades e inadimplência"),
    ("financeiro", "criar", "Gerar mensalidades"),
    ("financeiro", "receber", "Registrar pagamentos"),
    ("financeiro", "cancelar", "Cancelar mensalidades"),
    ("relatorios", "visualizar", "Visualizar e exportar relatórios PDF/Excel"),
    ("usuarios", "visualizar", "Consultar usuários e permissões"),
    ("usuarios", "gerenciar", "Criar, editar usuários e gerenciar permissões"),
    ("auditoria", "visualizar", "Consultar logs de auditoria"),
    ("backups", "gerenciar", "Executar e baixar backups"),
    ("configuracoes", "gerenciar", "Alterar configurações do sistema"),
]

MATRIZ_PERFIS = {
    "Secretaria": {
        ("dashboard", "visualizar"),
        ("cursos", "visualizar"),
        ("series", "visualizar"),
        ("turmas", "visualizar"), ("turmas", "criar"), ("turmas", "editar"),
        ("alunos", "visualizar"), ("alunos", "criar"), ("alunos", "editar"),
        ("matriculas", "visualizar"), ("matriculas", "criar"), ("matriculas", "editar"),
        ("disciplinas", "visualizar"),
        ("professores", "visualizar"),
        ("notas", "visualizar"), ("notas", "progredir"),
        ("frequencia", "visualizar"),
        ("relatorios", "visualizar"),
    },
    "Coordenação": {
        ("dashboard", "visualizar"),
        ("cursos", "visualizar"), ("cursos", "criar"), ("cursos", "editar"),
        ("series", "visualizar"), ("series", "criar"), ("series", "editar"),
        ("turmas", "visualizar"), ("turmas", "criar"), ("turmas", "editar"),
        ("alunos", "visualizar"),
        ("matriculas", "visualizar"),
        ("disciplinas", "visualizar"), ("disciplinas", "criar"), ("disciplinas", "editar"),
        ("conteudos", "visualizar"), ("conteudos", "criar"), ("conteudos", "editar"),
        ("professores", "visualizar"), ("professores", "criar"), ("professores", "editar"),
        ("notas", "visualizar"), ("notas", "lancar"), ("notas", "progredir"),
        ("frequencia", "visualizar"),
        ("relatorios", "visualizar"),
    },
    "Professor": {
        ("dashboard", "visualizar"),
        ("turmas", "visualizar"),
        ("alunos", "visualizar"),
        ("disciplinas", "visualizar"),
        ("conteudos", "visualizar"), ("conteudos", "criar"), ("conteudos", "editar"),
        ("notas", "visualizar"), ("notas", "lancar"),
        ("frequencia", "visualizar"), ("frequencia", "lancar"),
        ("relatorios", "visualizar"),
    },
    "Financeiro": {
        ("dashboard", "visualizar"),
        ("alunos", "visualizar"),
        ("matriculas", "visualizar"),
        ("financeiro", "visualizar"), ("financeiro", "criar"), ("financeiro", "receber"), ("financeiro", "cancelar"),
        ("relatorios", "visualizar"),
    },
    "Aluno": {
        ("dashboard", "visualizar"),
        ("disciplinas", "visualizar"),
        ("conteudos", "visualizar"),
        ("notas", "visualizar"),
        ("frequencia", "visualizar"),
        ("financeiro", "visualizar"),
    },
}

CONFIGS_PADRAO = [
    ("nome_instituicao", "Escola Técnica Estadual Modelo", "Nome oficial da instituição"),
    ("cnpj_instituicao", "12.345.678/0001-90", "CNPJ da escola técnica"),
    ("endereco_instituicao", "Av. da Tecnologia, 1000 - Centro", "Endereço da instituição"),
    ("telefone_instituicao", "(11) 3000-4000", "Telefone de contato"),
    ("nota_minima_aprovacao", "6.0", "Nota mínima para aprovação"),
    ("frequencia_minima_percentual", "75.0", "Frequência mínima exigida (%)"),
    ("backup_automatico_horario", "02:00", "Horário do backup automático diário"),
    ("backup_automatico_ativo", "true", "Ativa backup automático diário"),
    ("ano_letivo_atual", "2026", "Ano letivo padrão"),
]


def run_seed(db: Session) -> None:
    # 1. Perfis
    perfis_map: dict[str, Perfil] = {}
    for nome, desc in PERFIS_PADRAO:
        perfil = db.query(Perfil).filter(Perfil.nome == nome).first()
        if not perfil:
            perfil = Perfil(nome=nome, descricao=desc, is_sistema=True)
            db.add(perfil)
            db.flush()
        perfis_map[nome] = perfil

    # 2. Permissões
    perms_map: dict[tuple[str, str], Permissao] = {}
    for modulo, acao, desc in PERMISSOES_PADRAO:
        perm = db.query(Permissao).filter(Permissao.modulo == modulo, Permissao.acao == acao).first()
        if not perm:
            perm = Permissao(modulo=modulo, acao=acao, descricao=desc)
            db.add(perm)
            db.flush()
        perms_map[(modulo, acao)] = perm

    # 3. Matriz Perfil x Permissão (se ainda não houver associações para o perfil)
    for perfil_nome, perfil in perfis_map.items():
        existing_count = db.query(PerfilPermissao).filter(PerfilPermissao.perfil_id == perfil.id).count()
        if existing_count == 0:
            allowed_set = set(perms_map.keys()) if perfil_nome == "Administrador" else MATRIZ_PERFIS.get(perfil_nome, set())
            for key, perm in perms_map.items():
                db.add(
                    PerfilPermissao(
                        perfil_id=perfil.id,
                        permissao_id=perm.id,
                        permitido=(key in allowed_set),
                    )
                )

    # 4. Configurações
    for chave, valor, desc in CONFIGS_PADRAO:
        if not db.query(ConfiguracaoSistema).filter(ConfiguracaoSistema.chave == chave).first():
            db.add(ConfiguracaoSistema(chave=chave, valor=valor, descricao=desc))

    # 5. Usuário Administrador padrão
    if not db.query(Usuario).filter(Usuario.username == "admin").first():
        db.add(
            Usuario(
                nome="Administrador do Sistema",
                email="admin@escolatecnica.edu.br",
                username="admin",
                senha_hash=hash_password("admin123"),
                perfil_id=perfis_map["Administrador"].id,
                ativo=True,
            )
        )

    db.commit()

    # 6. Dados de demonstração iniciais (apenas se banco estiver sem cursos e SEED_DEMO_DATA=true)
    if settings.SEED_DEMO_DATA and db.query(Curso).count() == 0:
        _seed_demo(db, perfis_map)


def _seed_demo(db: Session, perfis_map: dict[str, Perfil]) -> None:
    curso_info = Curso(
        nome="Técnico em Informática",
        sigla="INFO",
        descricao="Formação técnica integrada em desenvolvimento de software, redes e banco de dados.",
        duracao_anos=3,
        turno="Manhã",
        carga_horaria_total=3200,
        status="Ativo",
    )
    curso_adm = Curso(
        nome="Técnico em Administração",
        sigla="ADM",
        descricao="Formação técnica em gestão empresarial, finanças e recursos humanos.",
        duracao_anos=3,
        turno="Noite",
        carga_horaria_total=2800,
        status="Ativo",
    )
    db.add_all([curso_info, curso_adm])
    db.flush()

    series_info = [
        Serie(curso_id=curso_info.id, nome="1º Ano", ordem=1),
        Serie(curso_id=curso_info.id, nome="2º Ano", ordem=2),
        Serie(curso_id=curso_info.id, nome="3º Ano", ordem=3),
    ]
    series_adm = [
        Serie(curso_id=curso_adm.id, nome="1º Ano", ordem=1),
        Serie(curso_id=curso_adm.id, nome="2º Ano", ordem=2),
        Serie(curso_id=curso_adm.id, nome="3º Ano", ordem=3),
    ]
    db.add_all(series_info + series_adm)
    db.flush()

    turma_info_1 = Turma(
        curso_id=curso_info.id,
        serie_id=series_info[0].id,
        ano_letivo=2026,
        nome="INFO-1A-2026",
        turno="Manhã",
        max_alunos=40,
        status="Aberta",
    )
    turma_adm_2 = Turma(
        curso_id=curso_adm.id,
        serie_id=series_adm[1].id,
        ano_letivo=2026,
        nome="ADM-2A-2026",
        turno="Noite",
        max_alunos=35,
        status="Aberta",
    )
    db.add_all([turma_info_1, turma_adm_2])
    db.flush()

    disc_lp = Disciplina(
        curso_id=curso_info.id, serie_id=series_info[0].id,
        nome="Lógica de Programação", sigla="LPR", carga_horaria=120, tipo="Técnica", status="Ativa"
    )
    disc_bd = Disciplina(
        curso_id=curso_info.id, serie_id=series_info[0].id,
        nome="Banco de Dados", sigla="BDD", carga_horaria=80, tipo="Técnica", status="Ativa"
    )
    disc_mat = Disciplina(
        curso_id=curso_info.id, serie_id=series_info[0].id,
        nome="Matemática Aplicada", sigla="MAT", carga_horaria=80, tipo="Núcleo Comum", status="Ativa"
    )
    db.add_all([disc_lp, disc_bd, disc_mat])
    db.flush()

    user_prof = Usuario(
        nome="Prof. Carlos Mendes",
        email="carlos.mendes@escolatecnica.edu.br",
        username="carlos.prof",
        senha_hash=hash_password("prof123"),
        perfil_id=perfis_map["Professor"].id,
        ativo=True,
    )
    db.add(user_prof)
    db.flush()

    prof = Professor(
        nome="Carlos Henrique Mendes",
        cpf="111.222.333-44",
        formacao="Mestrado em Ciência da Computação",
        telefone="(11) 98888-1111",
        email="carlos.mendes@escolatecnica.edu.br",
        especialidade="Engenharia de Software e Banco de Dados",
        ativo=True,
        usuario_id=user_prof.id,
    )
    db.add(prof)
    db.flush()

    db.add_all([
        TurmaDisciplina(turma_id=turma_info_1.id, disciplina_id=disc_lp.id, professor_id=prof.id),
        TurmaDisciplina(turma_id=turma_info_1.id, disciplina_id=disc_bd.id, professor_id=prof.id),
        TurmaDisciplina(turma_id=turma_info_1.id, disciplina_id=disc_mat.id, professor_id=prof.id),
    ])

    cp = ConteudoProgramatico(disciplina_id=disc_lp.id, ano_letivo=2026, versao_atual=1)
    db.add(cp)
    db.flush()
    db.add(
        ConteudoProgramaticoVersao(
            conteudo_id=cp.id,
            versao=1,
            conteudo_programatico="Algoritmos, variáveis, estruturas condicionais, laços e funções em Python.",
            objetivos="Desenvolver raciocínio lógico e capacidade de resolver problemas computacionais.",
            competencias="Analisar problemas e projetar algoritmos estruturados.",
            habilidades="Escrever, depurar e testar programas estruturados.",
            justificativa_alteracao="Versão inicial do plano de ensino 2026",
        )
    )

    end1 = Endereco(
        cep="01001-000", logradouro="Rua das Flores", numero="120",
        bairro="Centro", cidade="São Paulo", estado="SP"
    )
    db.add(end1)
    db.flush()

    resp1 = Responsavel(nome="Maria Silva", cpf="222.333.444-55", telefone="(11) 97777-2222")
    db.add(resp1)
    db.flush()

    aluno1 = Aluno(
        matricula="20260001",
        nome_completo="Ana Clara Silva",
        cpf="333.444.555-66",
        rg="45.678.901-2",
        sexo="Feminino",
        data_nascimento=date(2009, 5, 14),
        telefone="(11) 96666-3333",
        whatsapp="(11) 96666-3333",
        email="ana.silva@aluno.escolatecnica.edu.br",
        endereco_id=end1.id,
        turma_ingresso_id=turma_info_1.id,
        data_matricula=date(2026, 2, 1),
        status="Matriculado",
    )
    db.add(aluno1)
    db.flush()

    db.add(AlunoResponsavel(aluno_id=aluno1.id, responsavel_id=resp1.id, tipo_vinculo="Mãe"))
    db.add(AlunoResponsavel(aluno_id=aluno1.id, responsavel_id=resp1.id, tipo_vinculo="Responsável Financeiro"))

    mat1 = Matricula(
        aluno_id=aluno1.id,
        curso_id=curso_info.id,
        serie_id=series_info[0].id,
        turma_id=turma_info_1.id,
        ano_letivo=2026,
        data_matricula=date(2026, 2, 1),
        status="Ativa",
        situacao_final="Cursando",
    )
    db.add(mat1)
    db.flush()

    db.add(
        Nota(
            matricula_id=mat1.id,
            disciplina_id=disc_lp.id,
            nota_b1=Decimal("8.50"),
            nota_final_b1=Decimal("8.50"),
            nota_b2=Decimal("7.80"),
            nota_final_b2=Decimal("7.80"),
            resultado_final="CURSANDO",
        )
    )

    aula1 = Aula(
        turma_id=turma_info_1.id,
        disciplina_id=disc_lp.id,
        professor_id=prof.id,
        data_aula=date(2026, 2, 10),
        quantidade_aulas=2,
        conteudo_ministrado="Introdução à Lógica de Programação",
    )
    db.add(aula1)
    db.flush()
    db.add(Frequencia(aula_id=aula1.id, matricula_id=mat1.id, situacao="Presença"))

    hoje = date.today()
    db.add_all([
        Mensalidade(
            aluno_id=aluno1.id, matricula_id=mat1.id, ano_referencia=2026, referencia="Matrícula",
            valor=Decimal("450.00"), valor_pago=Decimal("450.00"),
            vencimento=date(2026, 1, 15), data_pagamento=date(2026, 1, 12),
            forma_pagamento="PIX", situacao="Pago"
        ),
        Mensalidade(
            aluno_id=aluno1.id, matricula_id=mat1.id, ano_referencia=2026, referencia="Janeiro",
            valor=Decimal("450.00"), valor_pago=Decimal("450.00"),
            vencimento=date(2026, 1, 20), data_pagamento=date(2026, 1, 19),
            forma_pagamento="Boleto", situacao="Pago"
        ),
        Mensalidade(
            aluno_id=aluno1.id, matricula_id=mat1.id, ano_referencia=2026, referencia="Fevereiro",
            valor=Decimal("450.00"), vencimento=hoje - timedelta(days=10), situacao="Atrasado"
        ),
        Mensalidade(
            aluno_id=aluno1.id, matricula_id=mat1.id, ano_referencia=2026, referencia="Março",
            valor=Decimal("450.00"), vencimento=hoje + timedelta(days=20), situacao="Aberto"
        ),
    ])
    db.commit()
