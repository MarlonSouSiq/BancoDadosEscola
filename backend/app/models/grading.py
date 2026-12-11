from sqlalchemy import Column, Date, DateTime, ForeignKey, Integer, Numeric, String, UniqueConstraint, func
from sqlalchemy.orm import relationship

from app.core.database import Base


class Nota(Base):
    __tablename__ = "notas"
    __table_args__ = (UniqueConstraint("matricula_id", "disciplina_id", name="uq_nota_matricula_disciplina"),)

    id = Column(Integer, primary_key=True, index=True)
    matricula_id = Column(Integer, ForeignKey("matriculas.id", ondelete="CASCADE"), nullable=False, index=True)
    disciplina_id = Column(Integer, ForeignKey("disciplinas.id", ondelete="CASCADE"), nullable=False)

    nota_b1 = Column(Numeric(4, 2))
    recuperacao_b1 = Column(Numeric(4, 2))
    nota_final_b1 = Column(Numeric(4, 2))

    nota_b2 = Column(Numeric(4, 2))
    recuperacao_b2 = Column(Numeric(4, 2))
    nota_final_b2 = Column(Numeric(4, 2))

    nota_b3 = Column(Numeric(4, 2))
    recuperacao_b3 = Column(Numeric(4, 2))
    nota_final_b3 = Column(Numeric(4, 2))

    nota_b4 = Column(Numeric(4, 2))
    recuperacao_b4 = Column(Numeric(4, 2))
    nota_final_b4 = Column(Numeric(4, 2))

    nota_ano = Column(Numeric(4, 2))
    recuperacao_final = Column(Numeric(4, 2))
    nota_final_ano = Column(Numeric(4, 2))
    resultado_final = Column(String(30), default="CURSANDO")

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    matricula = relationship("Matricula", back_populates="notas")
    disciplina = relationship("Disciplina")


class Aula(Base):
    __tablename__ = "aulas"
    __table_args__ = (UniqueConstraint("turma_id", "disciplina_id", "data_aula", name="uq_aula_turma_disciplina_data"),)

    id = Column(Integer, primary_key=True, index=True)
    turma_id = Column(Integer, ForeignKey("turmas.id", ondelete="CASCADE"), nullable=False, index=True)
    disciplina_id = Column(Integer, ForeignKey("disciplinas.id", ondelete="CASCADE"), nullable=False)
    professor_id = Column(Integer, ForeignKey("professores.id", ondelete="SET NULL"))
    data_aula = Column(Date, nullable=False)
    quantidade_aulas = Column(Integer, nullable=False, default=1)
    conteudo_ministrado = Column(String(255))
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    turma = relationship("Turma")
    disciplina = relationship("Disciplina")
    professor = relationship("Professor")
    frequencias = relationship("Frequencia", back_populates="aula", cascade="all, delete-orphan")


class Frequencia(Base):
    __tablename__ = "frequencias"
    __table_args__ = (UniqueConstraint("aula_id", "matricula_id", name="uq_frequencia_aula_matricula"),)

    id = Column(Integer, primary_key=True, index=True)
    aula_id = Column(Integer, ForeignKey("aulas.id", ondelete="CASCADE"), nullable=False)
    matricula_id = Column(Integer, ForeignKey("matriculas.id", ondelete="CASCADE"), nullable=False, index=True)
    situacao = Column(String(25), nullable=False)  # Presença | Falta | Falta Justificada
    observacao = Column(String(255))
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    aula = relationship("Aula", back_populates="frequencias")
    matricula = relationship("Matricula", back_populates="frequencias")


class FrequenciaMensal(Base):
    __tablename__ = "frequencias_mensais"
    __table_args__ = (
        UniqueConstraint(
            "matricula_id",
            "disciplina_id",
            "ano_letivo",
            "mes",
            name="uq_freq_mensal_mat_disc_ano_mes",
        ),
    )

    id = Column(Integer, primary_key=True, index=True)
    turma_id = Column(Integer, ForeignKey("turmas.id", ondelete="CASCADE"), nullable=False, index=True)
    disciplina_id = Column(Integer, ForeignKey("disciplinas.id", ondelete="CASCADE"), nullable=False)
    matricula_id = Column(Integer, ForeignKey("matriculas.id", ondelete="CASCADE"), nullable=False, index=True)
    professor_id = Column(Integer, ForeignKey("professores.id", ondelete="SET NULL"))
    ano_letivo = Column(Integer, nullable=False)
    mes = Column(Integer, nullable=False)  # 1..12
    aulas_dadas = Column(Integer, nullable=False, default=20)
    faltas = Column(Integer, nullable=False, default=0)
    faltas_justificadas = Column(Integer, nullable=False, default=0)
    observacao = Column(String(255))
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    turma = relationship("Turma")
    disciplina = relationship("Disciplina")
    matricula = relationship("Matricula")
    professor = relationship("Professor")
