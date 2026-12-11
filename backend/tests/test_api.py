from datetime import date
import os
from pathlib import Path

os.environ["USE_SQLITE_FALLBACK"] = "true"
os.environ["AUTO_RUN_MIGRATIONS"] = "false"
os.environ["SEED_DEMO_DATA"] = "false"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.database import Base, get_db
from app.main import app
from app.services.seed_service import run_seed


@pytest.fixture(scope="module")
def client(tmp_path_factory):
    db_file = tmp_path_factory.mktemp("db") / "test_escola.db"
    engine = create_engine(f"sqlite:///{db_file.as_posix()}", connect_args={"check_same_thread": False})
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    db = TestingSessionLocal()
    run_seed(db)
    db.close()

    def override_get_db():
        session = TestingSessionLocal()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def _auth_headers(client: TestClient, username: str = "admin", senha: str = "admin123") -> dict:
    resp = client.post("/api/auth/login", json={"username": username, "senha": senha})
    assert resp.status_code == 200, resp.text
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_fluxo_completo_14_modulos(client: TestClient):
    headers = _auth_headers(client)

    # 1. Módulo 1 - Cursos
    r_curso = client.post(
        "/api/cursos",
        json={
            "nome": "Técnico em Mecatrônica",
            "sigla": "MEC",
            "descricao": "Curso técnico completo",
            "duracao_anos": 3,
            "turno": "Manhã",
            "carga_horaria_total": 3000,
            "status": "Ativo",
        },
        headers=headers,
    )
    assert r_curso.status_code == 201, r_curso.text
    curso_id = r_curso.json()["id"]

    # 2. Módulo 2 - Séries (1º, 2º e 3º Ano)
    series_ids = []
    for ordem, nome in [(1, "1º Ano"), (2, "2º Ano"), (3, "3º Ano")]:
        rs = client.post(
            "/api/series",
            json={"curso_id": curso_id, "nome": nome, "ordem": ordem},
            headers=headers,
        )
        assert rs.status_code == 201, rs.text
        series_ids.append(rs.json()["id"])

    # 3. Módulo 3 - Turmas (Abrir e Cancelar)
    rt1 = client.post(
        "/api/turmas",
        json={
            "curso_id": curso_id,
            "serie_id": series_ids[0],
            "ano_letivo": 2026,
            "turno": "Manhã",
            "max_alunos": 30,
        },
        headers=headers,
    )
    assert rt1.status_code == 201, rt1.text
    turma1_id = rt1.json()["id"]
    assert rt1.json()["nome"] == "MEC-1A-2026"

    rt_cancel = client.post(
        "/api/turmas",
        json={
            "curso_id": curso_id,
            "serie_id": series_ids[0],
            "ano_letivo": 2026,
            "nome": "MEC-1B-2026",
            "turno": "Tarde",
            "max_alunos": 30,
        },
        headers=headers,
    )
    assert rt_cancel.status_code == 201
    r_canc = client.post(f"/api/turmas/{rt_cancel.json()['id']}/cancelar", headers=headers)
    assert r_canc.status_code == 200
    assert r_canc.json()["status"] == "Cancelada"

    # 4. Módulo 6 - Disciplinas (para 1º Ano e 3º Ano)
    rd1 = client.post(
        "/api/disciplinas",
        json={
            "curso_id": curso_id,
            "serie_id": series_ids[0],
            "nome": "Eletrônica Digital",
            "sigla": "ELD",
            "carga_horaria": 100,
            "tipo": "Técnica",
        },
        headers=headers,
    )
    assert rd1.status_code == 201, rd1.text
    disc1_id = rd1.json()["id"]

    rd3 = client.post(
        "/api/disciplinas",
        json={
            "curso_id": curso_id,
            "serie_id": series_ids[2],
            "nome": "TCC Mecatrônica",
            "sigla": "TCC",
            "carga_horaria": 120,
            "tipo": "Técnica",
        },
        headers=headers,
    )
    assert rd3.status_code == 201
    disc3_id = rd3.json()["id"]

    # 5. Módulo 7 - Conteúdo Programático + Versionamento
    rc1 = client.post(
        "/api/conteudos",
        json={
            "disciplina_id": disc1_id,
            "ano_letivo": 2026,
            "conteudo_programatico": "Portas lógicas e álgebra booleana",
            "objetivos": "Compreender circuitos combinacionais",
            "competencias": "Projetar circuitos digitais",
            "habilidades": "Montar protoboards digitais",
        },
        headers=headers,
    )
    assert rc1.status_code == 201
    assert rc1.json()["versao_atual"] == 1
    conteudo_id = rc1.json()["id"]

    rc2 = client.put(
        f"/api/conteudos/{conteudo_id}",
        json={
            "conteudo_programatico": "Portas lógicas, álgebra booleana e flip-flops",
            "objetivos": "Compreender circuitos combinacionais e sequenciais",
            "competencias": "Projetar circuitos digitais",
            "habilidades": "Montar protoboards digitais",
            "justificativa_alteracao": "Inclusão de flip-flops",
        },
        headers=headers,
    )
    assert rc2.status_code == 200
    assert rc2.json()["versao_atual"] == 2
    assert len(rc2.json()["versoes"]) == 2

    # 6. Módulo 8 - Professores
    rprof = client.post(
        "/api/professores",
        json={
            "nome": "Prof. Marcos Oliveira",
            "cpf": "999.888.777-66",
            "formacao": "Engenharia Elétrica",
            "telefone": "(11) 99999-0000",
            "email": "marcos@escola.edu.br",
            "especialidade": "Automação",
        },
        headers=headers,
    )
    assert rprof.status_code == 201
    prof_id = rprof.json()["id"]

    # 7. Módulo 4 - Alunos + Upload Documento
    raluno = client.post(
        "/api/alunos",
        json={
            "nome_completo": "Lucas Ferreira",
            "cpf": "444.555.666-77",
            "rg": "12.345.678-9",
            "sexo": "Masculino",
            "data_nascimento": "2008-03-15",
            "telefone": "(11) 91234-5678",
            "email": "lucas@aluno.edu.br",
            "endereco": {
                "cep": "01000-000",
                "logradouro": "Av. Brasil",
                "numero": "500",
                "bairro": "Centro",
                "cidade": "São Paulo",
                "estado": "SP",
            },
            "responsaveis": [
                {"tipo_vinculo": "Pai", "nome": "João Ferreira", "telefone": "(11) 91111-2222", "cpf": "123.123.123-12"}
            ],
        },
        headers=headers,
    )
    assert raluno.status_code == 201, raluno.text
    aluno_id = raluno.json()["id"]
    assert len(raluno.json()["matricula"]) >= 8

    rdoc = client.post(
        f"/api/alunos/{aluno_id}/documentos",
        data={"tipo_documento": "RG"},
        files={"arquivo": ("rg_lucas.txt", b"conteudo documento rg", "text/plain")},
        headers=headers,
    )
    assert rdoc.status_code == 201

    # 8. Módulo 5 - Matrícula
    rmat = client.post(
        "/api/matriculas",
        json={"aluno_id": aluno_id, "turma_id": turma1_id},
        headers=headers,
    )
    assert rmat.status_code == 201
    mat1_id = rmat.json()["id"]

    # 9. Módulo 10 - Frequência (100% presente)
    rcham = client.post(
        "/api/frequencia/chamada",
        json={
            "turma_id": turma1_id,
            "disciplina_id": disc1_id,
            "professor_id": prof_id,
            "data_aula": "2026-03-10",
            "quantidade_aulas": 4,
            "conteudo_ministrado": "Aula inaugural",
            "registros": [{"matricula_id": mat1_id, "situacao": "Presença"}],
        },
        headers=headers,
    )
    assert rcham.status_code == 201

    # 10. Módulo 9 - Notas com regra de recuperação bimestral (<6) e final
    # B1: 4.0 + Rec 7.0 -> Final B1 = 7.0
    # B2: 5.0 + Rec 4.0 -> Final B2 = 5.0 (maior entre 5 e 4)
    # B3: 8.0 -> Final B3 = 8.0
    # B4: 8.0 -> Final B4 = 8.0
    # Nota Ano = (7 + 5 + 8 + 8) / 4 = 7.0 -> APROVADO!
    rnota = client.post(
        "/api/notas/lancar",
        json={
            "matricula_id": mat1_id,
            "disciplina_id": disc1_id,
            "nota_b1": 4.0,
            "recuperacao_b1": 7.0,
            "nota_b2": 5.0,
            "recuperacao_b2": 4.0,
            "nota_b3": 8.0,
            "nota_b4": 8.0,
        },
        headers=headers,
    )
    assert rnota.status_code == 200, rnota.text
    n_data = rnota.json()
    assert n_data["nota_final_b1"] == 7.0
    assert n_data["nota_final_b2"] == 5.0
    assert n_data["nota_ano"] == 7.0
    assert n_data["nota_final_ano"] == 7.0
    assert n_data["resultado_final"] == "APROVADO"

    # Progressão automática 1º Ano -> 2º Ano
    rprog1 = client.post(f"/api/notas/progressao/{mat1_id}", headers=headers)
    assert rprog1.status_code == 200
    assert rprog1.json()["situacao_consolidada"] == "Aprovado"
    assert rprog1.json()["proxima_serie"] == "2º Ano"

    # Agora testar conclusão no 3º Ano -> CURSO FINALIZADO + Aluno Formado
    rt3 = client.post(
        "/api/turmas",
        json={"curso_id": curso_id, "serie_id": series_ids[2], "ano_letivo": 2028, "turno": "Manhã"},
        headers=headers,
    )
    assert rt3.status_code == 201
    turma3_id = rt3.json()["id"]

    rmat3 = client.post(
        f"/api/matriculas/{mat1_id}/rematricular",
        json={"nova_turma_id": turma3_id},
        headers=headers,
    )
    assert rmat3.status_code == 201
    mat3_id = rmat3.json()["id"]

    rnota3 = client.post(
        "/api/notas/lancar",
        json={
            "matricula_id": mat3_id,
            "disciplina_id": disc3_id,
            "nota_b1": 5.0,
            "nota_b2": 5.0,
            "nota_b3": 5.0,
            "nota_b4": 5.0,
            "recuperacao_final": 7.5,
        },
        headers=headers,
    )
    assert rnota3.status_code == 200
    assert rnota3.json()["nota_ano"] == 5.0
    assert rnota3.json()["nota_final_ano"] == 7.5
    assert rnota3.json()["resultado_final"] == "APROVADO"

    rprog3 = client.post(f"/api/notas/progressao/{mat3_id}", headers=headers)
    assert rprog3.status_code == 200
    assert rprog3.json()["situacao_consolidada"] == "Curso Finalizado"
    assert rprog3.json()["novo_status_aluno"] == "Formado"

    # Testar frequência mensal consolidada (soma dos meses no ano) e regra <75% Reprovado por Falta
    raluno2 = client.post(
        "/api/alunos",
        json={
            "nome_completo": "Pedro Faltoso",
            "cpf": "555.666.777-88",
            "data_nascimento": "2008-06-10",
            "turma_ingresso_id": turma1_id,
        },
        headers=headers,
    )
    assert raluno2.status_code == 201
    aluno2_id = raluno2.json()["id"]
    rmats2 = client.get(f"/api/matriculas?aluno_id={aluno2_id}", headers=headers).json()
    mat2_id = rmats2[0]["id"]

    # Março: 20 aulas, 6 faltas; Abril: 20 aulas, 8 faltas -> Total ano: 40 aulas, 14 faltas, 26 presenças (65% < 75%)
    rmensal1 = client.post(
        "/api/frequencia/mensal",
        json={
            "turma_id": turma1_id,
            "disciplina_id": disc1_id,
            "ano_letivo": 2026,
            "mes": 3,
            "aulas_dadas": 20,
            "registros": [{"matricula_id": mat2_id, "faltas": 6}],
        },
        headers=headers,
    )
    assert rmensal1.status_code == 201
    rmensal2 = client.post(
        "/api/frequencia/mensal",
        json={
            "turma_id": turma1_id,
            "disciplina_id": disc1_id,
            "ano_letivo": 2026,
            "mes": 4,
            "aulas_dadas": 20,
            "registros": [{"matricula_id": mat2_id, "faltas": 8}],
        },
        headers=headers,
    )
    assert rmensal2.status_code == 201

    rlist_m = client.get(
        f"/api/frequencia/mensal?turma_id={turma1_id}&disciplina_id={disc1_id}&ano_letivo=2026&mes=3",
        headers=headers,
    )
    assert rlist_m.status_code == 200
    assert rlist_m.json()[0]["faltas"] == 6

    rfreq_res = client.get(f"/api/frequencia/resumo?matricula_id={mat2_id}&ano_letivo=2026", headers=headers).json()
    assert rfreq_res[0]["meses_lancados"] == 2
    assert rfreq_res[0]["total_aulas"] == 40
    assert rfreq_res[0]["total_faltas"] == 14
    assert rfreq_res[0]["total_presencas"] == 26
    assert rfreq_res[0]["percentual_frequencia"] == 65.0
    assert rfreq_res[0]["situacao_frequencia"] == "Reprovado por Falta"

    # 11. Módulo 11 - Financeiro
    rcarne = client.post(
        "/api/financeiro/carne",
        json={
            "aluno_id": aluno_id,
            "matricula_id": mat1_id,
            "ano_referencia": 2026,
            "valor_matricula": 500.0,
            "valor_mensalidade": 400.0,
            "dia_vencimento": 10,
            "incluir_matricula": True,
            "mes_inicio": 1,
            "mes_fim": 3,
        },
        headers=headers,
    )
    assert rcarne.status_code == 201
    assert len(rcarne.json()) == 4
    parcela_id = rcarne.json()[0]["id"]

    rpag = client.post(
        f"/api/financeiro/mensalidades/{parcela_id}/pagar",
        json={"data_pagamento": str(date.today()), "forma_pagamento": "PIX", "valor_pago": 500.0},
        headers=headers,
    )
    assert rpag.status_code == 200
    assert rpag.json()["situacao"] == "Pago"

    rfin_filtro = client.get(
        f"/api/financeiro/mensalidades?aluno_id={aluno_id}&ano_referencia=2026&referencia=Matrícula&forma_pagamento=PIX",
        headers=headers,
    )
    assert rfin_filtro.status_code == 200
    assert len(rfin_filtro.json()) == 1
    assert rfin_filtro.json()[0]["forma_pagamento"] == "PIX"

    # 12. Módulo 12 - Dashboard
    rdash = client.get("/api/dashboard?ano_letivo=2026", headers=headers)
    assert rdash.status_code == 200
    assert rdash.json()["total_alunos"] >= 2
    assert rdash.json()["total_cursos"] >= 1

    # 13. Módulo 13 - Relatórios PDF e Excel + Listar/Exportar alunos da turma
    rturma_alunos = client.get(f"/api/turmas/{turma1_id}/alunos", headers=headers)
    assert rturma_alunos.status_code == 200
    assert len(rturma_alunos.json()) >= 2
    assert rturma_alunos.json()[0]["nome_completo"] <= rturma_alunos.json()[1]["nome_completo"]

    for fmt in ("pdf", "excel"):
        rexp = client.get(f"/api/turmas/{turma1_id}/alunos/exportar/{fmt}", headers=headers)
        assert rexp.status_code == 200
        assert len(rexp.content) > 100

    for tipo in ("alunos_por_turma", "boletim", "historico", "frequencia", "pagamentos", "inadimplencia", "professores", "disciplinas", "cursos"):
        for fmt in ("pdf", "excel"):
            rrel = client.get(f"/api/relatorios/{tipo}/{fmt}", headers=headers)
            assert rrel.status_code == 200, f"Falha em {tipo}/{fmt}"
            assert len(rrel.content) > 100

    # 14. Auditoria & Backup
    raudit = client.get("/api/admin/auditoria", headers=headers)
    assert raudit.status_code == 200
    assert len(raudit.json()) > 0

    rbkp = client.post("/api/admin/backups/executar", headers=headers)
    assert rbkp.status_code == 200
    assert rbkp.json()["status"] == "Sucesso"
    assert Path(rbkp.json()["caminho_arquivo"]).exists()
