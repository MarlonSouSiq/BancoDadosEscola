from datetime import date
from pathlib import Path
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.database import SessionLocal
from app.models.academic import Curso, Disciplina, Serie, Turma, TurmaDisciplina
from app.models.student import Aluno, AlunoResponsavel, Endereco, Matricula, Responsavel

PRIMEIROS_NOMES_M = [
    "Lucas", "Gabriel", "Matheus", "Pedro", "Rafael", "Bruno", "Felipe", "Gustavo",
    "Henrique", "Thiago", "Leonardo", "Vinícius", "Daniel", "Eduardo", "Rodrigo",
    "Cauã", "Enzo", "Murilo", "Heitor", "Samuel", "Arthur", "Davi", "João", "Miguel",
]
PRIMEIROS_NOMES_F = [
    "Ana", "Beatriz", "Mariana", "Juliana", "Camila", "Larissa", "Fernanda", "Gabriela",
    "Amanda", "Letícia", "Isabela", "Sofia", "Valentina", "Helena", "Laura", "Clara",
    "Bianca", "Carolina", "Manuela", "Yasmin", "Vitória", "Lívia", "Natália", "Rafaela",
]
SOBRENOMES = [
    "Silva", "Santos", "Oliveira", "Souza", "Rodrigues", "Ferreira", "Alves", "Pereira",
    "Lima", "Gomes", "Costa", "Ribeiro", "Martins", "Carvalho", "Almeida", "Lopes",
    "Soares", "Fernandes", "Vieira", "Barbosa", "Rocha", "Dias", "Nascimento", "Mendes",
]
LOGRADOUROS = [
    "Rua das Acácias", "Av. Paulista", "Rua XV de Novembro", "Av. Brasil", "Rua Sete de Setembro",
    "Rua Dom Pedro II", "Av. Independência", "Rua Santa Catarina", "Rua Marechal Deodoro",
]
BAIRROS = [
    "Centro", "Jardim América", "Vila Nova", "Bela Vista", "Santa Cecília", "Moema", "Pinheiros",
]
CIDADES = [
    ("São Paulo", "SP"), ("Campinas", "SP"), ("Santo André", "SP"), ("Guarulhos", "SP"),
]


def _gerar_cpf_valido(seed_num: int) -> str:
    base = [int(d) for d in f"{100000000 + seed_num:09d}"]
    soma1 = sum(base[i] * (10 - i) for i in range(9))
    d1 = (soma1 * 10) % 11
    d1 = 0 if d1 == 10 else d1
    base.append(d1)
    soma2 = sum(base[i] * (11 - i) for i in range(10))
    d2 = (soma2 * 10) % 11
    d2 = 0 if d2 == 10 else d2
    base.append(d2)
    s = "".join(str(x) for x in base)
    return f"{s[0:3]}.{s[3:6]}.{s[6:9]}-{s[9:11]}"


def _proximo_numero_matricula(db) -> int:
    mats = [a.matricula for a in db.query(Aluno.matricula).all() if a.matricula.startswith("2026")]
    seqs = []
    for m in mats:
        try:
            seqs.append(int(m[4:]))
        except ValueError:
            pass
    return (max(seqs) + 1) if seqs else 1


def popular_turmas_e_alunos():
    rng = random.Random(2026)
    db = SessionLocal()
    try:
        cursos = db.query(Curso).order_by(Curso.id.asc()).all()
        if not cursos:
            raise RuntimeError("Nenhum curso encontrado no banco.")

        turmas_criadas = []
        turmas_alvo = []

        for curso in cursos:
            series = (
                db.query(Serie)
                .filter(Serie.curso_id == curso.id)
                .order_by(Serie.ordem.asc())
                .all()
            )
            for serie in series:
                turma = (
                    db.query(Turma)
                    .filter(
                        Turma.curso_id == curso.id,
                        Turma.serie_id == serie.id,
                        Turma.ano_letivo == 2026,
                    )
                    .first()
                )
                if not turma:
                    nome_turma = f"{curso.sigla}-{serie.ordem}A-2026"
                    turma = Turma(
                        curso_id=curso.id,
                        serie_id=serie.id,
                        ano_letivo=2026,
                        nome=nome_turma,
                        turno=curso.turno,
                        max_alunos=40,
                        status="Aberta",
                    )
                    db.add(turma)
                    db.flush()
                    discs = db.query(Disciplina).filter(
                        Disciplina.curso_id == curso.id,
                        Disciplina.serie_id == serie.id,
                        Disciplina.status == "Ativa",
                    ).all()
                    for d in discs:
                        db.add(TurmaDisciplina(turma_id=turma.id, disciplina_id=d.id))
                    turmas_criadas.append(turma.nome)
                turmas_alvo.append((turma, serie.ordem))

        db.flush()

        seq_mat = _proximo_numero_matricula(db)
        cpf_seed = 1000 + db.query(Aluno).count() * 7
        existing_cpfs = {row[0] for row in db.query(Aluno.cpf).all()}
        alunos_criados = 0

        # Quantidades variadas entre 10 e 15 alunos por turma
        alvos_qtd = [12, 11, 14, 13, 12, 10, 15, 11, 13]

        for idx, (turma, serie_ordem) in enumerate(turmas_alvo):
            qtd_atual = (
                db.query(Matricula)
                .filter(Matricula.turma_id == turma.id, Matricula.status.in_(["Ativa", "Rematriculada"]))
                .count()
            )
            alvo = alvos_qtd[idx % len(alvos_qtd)]
            faltam = max(0, alvo - qtd_atual)

            for _ in range(faltam):
                feminino = (seq_mat % 2 == 1)
                primeiro = rng.choice(PRIMEIROS_NOMES_F if feminino else PRIMEIROS_NOMES_M)
                sob1 = rng.choice(SOBRENOMES)
                sob2 = rng.choice([s for s in SOBRENOMES if s != sob1])
                nome_completo = f"{primeiro} {sob1} {sob2}"

                while True:
                    cpf_seed += 1
                    cpf = _gerar_cpf_valido(cpf_seed)
                    if cpf not in existing_cpfs:
                        existing_cpfs.add(cpf)
                        break

                num_matricula = f"2026{seq_mat:04d}"
                seq_mat += 1

                cidade, uf = rng.choice(CIDADES)
                end = Endereco(
                    cep=f"0{rng.randint(1000, 9999)}-{rng.randint(100, 999)}",
                    logradouro=rng.choice(LOGRADOUROS),
                    numero=str(rng.randint(10, 1999)),
                    bairro=rng.choice(BAIRROS),
                    cidade=cidade,
                    estado=uf,
                )
                db.add(end)
                db.flush()

                resp_nome = f"{rng.choice(PRIMEIROS_NOMES_F)} {sob1} {sob2}"
                resp_tel = f"(11) 9{rng.randint(7000, 9999)}-{rng.randint(1000, 9999)}"
                cpf_seed += 1
                resp = Responsavel(
                    nome=resp_nome,
                    cpf=_gerar_cpf_valido(cpf_seed),
                    telefone=resp_tel,
                )
                db.add(resp)
                db.flush()

                ano_nasc = 2011 - serie_ordem
                tel_aluno = f"(11) 9{rng.randint(6000, 9999)}-{rng.randint(1000, 9999)}"
                email_slug = f"{primeiro.lower()}.{sob1.lower()}.{num_matricula}".replace("í", "i").replace("á", "a").replace("ã", "a").replace("é", "e").replace("ó", "o")

                aluno = Aluno(
                    matricula=num_matricula,
                    nome_completo=nome_completo,
                    cpf=cpf,
                    rg=f"{rng.randint(10, 59)}.{rng.randint(100, 999)}.{rng.randint(100, 999)}-{rng.randint(0, 9)}",
                    sexo="Feminino" if feminino else "Masculino",
                    data_nascimento=date(ano_nasc, rng.randint(1, 12), rng.randint(1, 28)),
                    telefone=tel_aluno,
                    whatsapp=tel_aluno,
                    email=f"{email_slug}@aluno.escolatecnica.edu.br",
                    endereco_id=end.id,
                    turma_ingresso_id=turma.id,
                    data_matricula=date(2026, 2, rng.randint(1, 20)),
                    status="Matriculado",
                )
                db.add(aluno)
                db.flush()

                db.add(AlunoResponsavel(aluno_id=aluno.id, responsavel_id=resp.id, tipo_vinculo="Mãe"))
                db.add(AlunoResponsavel(aluno_id=aluno.id, responsavel_id=resp.id, tipo_vinculo="Responsável Financeiro"))

                db.add(
                    Matricula(
                        aluno_id=aluno.id,
                        curso_id=turma.curso_id,
                        serie_id=turma.serie_id,
                        turma_id=turma.id,
                        ano_letivo=turma.ano_letivo,
                        data_matricula=aluno.data_matricula,
                        status="Ativa",
                        situacao_final="Cursando",
                    )
                )
                alunos_criados += 1

        db.commit()

        print("Turmas criadas:", turmas_criadas)
        print("Novos alunos criados:", alunos_criados)
        for turma, _ in turmas_alvo:
            total = db.query(Matricula).filter(Matricula.turma_id == turma.id, Matricula.status.in_(["Ativa", "Rematriculada"])).count()
            print(f" - {turma.nome}: {total} alunos")
    finally:
        db.close()


if __name__ == "__main__":
    popular_turmas_e_alunos()
