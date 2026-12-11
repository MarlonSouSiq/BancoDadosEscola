from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint, func
from sqlalchemy.orm import relationship

from app.core.database import Base


class Curso(Base):
    __tablename__ = "cursos"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(150), nullable=False)
    sigla = Column(String(20), nullable=False, unique=True, index=True)
    descricao = Column(Text)
    duracao_anos = Column(Integer, nullable=False, default=3)
    turno = Column(String(20), nullable=False)
    carga_horaria_total = Column(Integer, nullable=False)
    status = Column(String(20), nullable=False, default="Ativo")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    series = relationship("Serie", back_populates="curso", cascade="all, delete-orphan", order_by="Serie.ordem")
    turmas = relationship("Turma", back_populates="curso")
    disciplinas = relationship("Disciplina", back_populates="curso")


class Serie(Base):
    __tablename__ = "series"
    __table_args__ = (
        UniqueConstraint("curso_id", "ordem", name="uq_series_curso_ordem"),
        UniqueConstraint("curso_id", "nome", name="uq_series_curso_nome"),
    )

    id = Column(Integer, primary_key=True, index=True)
    curso_id = Column(Integer, ForeignKey("cursos.id", ondelete="CASCADE"), nullable=False, index=True)
    nome = Column(String(80), nullable=False)
    ordem = Column(Integer, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    curso = relationship("Curso", back_populates="series")
    turmas = relationship("Turma", back_populates="serie")
    disciplinas = relationship("Disciplina", back_populates="serie")


class Turma(Base):
    __tablename__ = "turmas"

    id = Column(Integer, primary_key=True, index=True)
    curso_id = Column(Integer, ForeignKey("cursos.id", ondelete="RESTRICT"), nullable=False)
    serie_id = Column(Integer, ForeignKey("series.id", ondelete="RESTRICT"), nullable=False)
    ano_letivo = Column(Integer, nullable=False, index=True)
    nome = Column(String(60), nullable=False, unique=True, index=True)
    turno = Column(String(20), nullable=False)
    max_alunos = Column(Integer, nullable=False, default=40)
    status = Column(String(20), nullable=False, default="Aberta")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    curso = relationship("Curso", back_populates="turmas")
    serie = relationship("Serie", back_populates="turmas")
    matriculas = relationship("Matricula", back_populates="turma")
    turma_disciplinas = relationship("TurmaDisciplina", back_populates="turma", cascade="all, delete-orphan")


class Disciplina(Base):
    __tablename__ = "disciplinas"
    __table_args__ = (UniqueConstraint("curso_id", "serie_id", "sigla", name="uq_disciplina_curso_serie_sigla"),)

    id = Column(Integer, primary_key=True, index=True)
    curso_id = Column(Integer, ForeignKey("cursos.id", ondelete="CASCADE"), nullable=False)
    serie_id = Column(Integer, ForeignKey("series.id", ondelete="CASCADE"), nullable=False)
    nome = Column(String(150), nullable=False)
    sigla = Column(String(20), nullable=False)
    carga_horaria = Column(Integer, nullable=False)
    tipo = Column(String(30), nullable=False)  # Técnica | Núcleo Comum
    status = Column(String(20), nullable=False, default="Ativa")  # Ativa | Inativa
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    curso = relationship("Curso", back_populates="disciplinas")
    serie = relationship("Serie", back_populates="disciplinas")
    conteudos = relationship("ConteudoProgramatico", back_populates="disciplina", cascade="all, delete-orphan")
    turma_disciplinas = relationship("TurmaDisciplina", back_populates="disciplina", cascade="all, delete-orphan")


class Professor(Base):
    __tablename__ = "professores"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(150), nullable=False)
    cpf = Column(String(14), nullable=False, unique=True, index=True)
    formacao = Column(String(150), nullable=False)
    telefone = Column(String(25))
    email = Column(String(150), nullable=False, unique=True)
    especialidade = Column(String(150), nullable=False)
    ativo = Column(Boolean, nullable=False, default=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id", ondelete="SET NULL"), unique=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    usuario = relationship("Usuario")
    turma_disciplinas = relationship("TurmaDisciplina", back_populates="professor")


class TurmaDisciplina(Base):
    __tablename__ = "turma_disciplinas"
    __table_args__ = (UniqueConstraint("turma_id", "disciplina_id", name="uq_turma_disciplina"),)

    id = Column(Integer, primary_key=True, index=True)
    turma_id = Column(Integer, ForeignKey("turmas.id", ondelete="CASCADE"), nullable=False)
    disciplina_id = Column(Integer, ForeignKey("disciplinas.id", ondelete="CASCADE"), nullable=False)
    professor_id = Column(Integer, ForeignKey("professores.id", ondelete="SET NULL"))

    turma = relationship("Turma", back_populates="turma_disciplinas")
    disciplina = relationship("Disciplina", back_populates="turma_disciplinas")
    professor = relationship("Professor", back_populates="turma_disciplinas")


class ConteudoProgramatico(Base):
    __tablename__ = "conteudos_programaticos"
    __table_args__ = (UniqueConstraint("disciplina_id", "ano_letivo", name="uq_conteudo_disciplina_ano"),)

    id = Column(Integer, primary_key=True, index=True)
    disciplina_id = Column(Integer, ForeignKey("disciplinas.id", ondelete="CASCADE"), nullable=False)
    ano_letivo = Column(Integer, nullable=False)
    versao_atual = Column(Integer, nullable=False, default=1)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    disciplina = relationship("Disciplina", back_populates="conteudos")
    versoes = relationship(
        "ConteudoProgramaticoVersao",
        back_populates="conteudo",
        cascade="all, delete-orphan",
        order_by="ConteudoProgramaticoVersao.versao.desc()",
    )


class ConteudoProgramaticoVersao(Base):
    __tablename__ = "conteudos_programaticos_versoes"
    __table_args__ = (UniqueConstraint("conteudo_id", "versao", name="uq_conteudo_versao"),)

    id = Column(Integer, primary_key=True, index=True)
    conteudo_id = Column(Integer, ForeignKey("conteudos_programaticos.id", ondelete="CASCADE"), nullable=False)
    versao = Column(Integer, nullable=False)
    conteudo_programatico = Column(Text, nullable=False)
    objetivos = Column(Text, nullable=False)
    competencias = Column(Text, nullable=False)
    habilidades = Column(Text, nullable=False)
    criado_por_id = Column(Integer, ForeignKey("usuarios.id", ondelete="SET NULL"))
    justificativa_alteracao = Column(String(255))
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    conteudo = relationship("ConteudoProgramatico", back_populates="versoes")
    criado_por = relationship("Usuario")
