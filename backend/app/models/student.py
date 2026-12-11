from sqlalchemy import BigInteger, Column, Date, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint, func
from sqlalchemy.orm import relationship

from app.core.database import Base


class Endereco(Base):
    __tablename__ = "enderecos"

    id = Column(Integer, primary_key=True, index=True)
    cep = Column(String(10))
    logradouro = Column(String(200))
    numero = Column(String(20))
    complemento = Column(String(100))
    bairro = Column(String(100))
    cidade = Column(String(100))
    estado = Column(String(2))
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)


class Responsavel(Base):
    __tablename__ = "responsaveis"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(150), nullable=False)
    cpf = Column(String(14))
    telefone = Column(String(25))
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)


class Aluno(Base):
    __tablename__ = "alunos"

    id = Column(Integer, primary_key=True, index=True)
    matricula = Column(String(30), nullable=False, unique=True, index=True)
    nome_completo = Column(String(150), nullable=False, index=True)
    nome_social = Column(String(150))
    cpf = Column(String(14), nullable=False, unique=True, index=True)
    rg = Column(String(30))
    sexo = Column(String(20))
    data_nascimento = Column(Date, nullable=False)
    foto_path = Column(String(500))
    telefone = Column(String(25))
    whatsapp = Column(String(25))
    email = Column(String(150))
    endereco_id = Column(Integer, ForeignKey("enderecos.id", ondelete="SET NULL"))
    turma_ingresso_id = Column(Integer, ForeignKey("turmas.id", ondelete="SET NULL"))
    data_matricula = Column(Date, nullable=False)
    status = Column(String(20), nullable=False, default="Matriculado", index=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id", ondelete="SET NULL"), unique=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    endereco = relationship("Endereco", cascade="all, delete")
    turma_ingresso = relationship("Turma", foreign_keys=[turma_ingresso_id])
    usuario = relationship("Usuario")
    responsaveis_associados = relationship(
        "AlunoResponsavel",
        back_populates="aluno",
        cascade="all, delete-orphan",
    )
    documentos = relationship("AlunoDocumento", back_populates="aluno", cascade="all, delete-orphan")
    matriculas = relationship("Matricula", back_populates="aluno", cascade="all, delete-orphan")
    mensalidades = relationship("Mensalidade", back_populates="aluno", cascade="all, delete-orphan")


class AlunoResponsavel(Base):
    __tablename__ = "aluno_responsaveis"
    __table_args__ = (UniqueConstraint("aluno_id", "tipo_vinculo", name="uq_aluno_responsavel_tipo"),)

    id = Column(Integer, primary_key=True, index=True)
    aluno_id = Column(Integer, ForeignKey("alunos.id", ondelete="CASCADE"), nullable=False)
    responsavel_id = Column(Integer, ForeignKey("responsaveis.id", ondelete="CASCADE"), nullable=False)
    tipo_vinculo = Column(String(30), nullable=False)  # Pai | Mãe | Responsável Financeiro

    aluno = relationship("Aluno", back_populates="responsaveis_associados")
    responsavel = relationship("Responsavel")


class AlunoDocumento(Base):
    __tablename__ = "aluno_documentos"

    id = Column(Integer, primary_key=True, index=True)
    aluno_id = Column(Integer, ForeignKey("alunos.id", ondelete="CASCADE"), nullable=False)
    tipo_documento = Column(String(80), nullable=False)
    nome_arquivo = Column(String(255), nullable=False)
    caminho_arquivo = Column(String(500), nullable=False)
    mime_type = Column(String(120))
    tamanho_bytes = Column(BigInteger)
    enviado_por_id = Column(Integer, ForeignKey("usuarios.id", ondelete="SET NULL"))
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    aluno = relationship("Aluno", back_populates="documentos")


class Matricula(Base):
    __tablename__ = "matriculas"
    __table_args__ = (UniqueConstraint("aluno_id", "turma_id", name="uq_matricula_aluno_turma"),)

    id = Column(Integer, primary_key=True, index=True)
    aluno_id = Column(Integer, ForeignKey("alunos.id", ondelete="CASCADE"), nullable=False, index=True)
    curso_id = Column(Integer, ForeignKey("cursos.id", ondelete="RESTRICT"), nullable=False)
    serie_id = Column(Integer, ForeignKey("series.id", ondelete="RESTRICT"), nullable=False)
    turma_id = Column(Integer, ForeignKey("turmas.id", ondelete="RESTRICT"), nullable=False, index=True)
    ano_letivo = Column(Integer, nullable=False)
    data_matricula = Column(Date, nullable=False)
    status = Column(String(30), nullable=False, default="Ativa")
    situacao_final = Column(String(40), default="Cursando")
    observacoes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    aluno = relationship("Aluno", back_populates="matriculas")
    curso = relationship("Curso")
    serie = relationship("Serie")
    turma = relationship("Turma", back_populates="matriculas")
    notas = relationship("Nota", back_populates="matricula", cascade="all, delete-orphan")
    frequencias = relationship("Frequencia", back_populates="matricula", cascade="all, delete-orphan")
