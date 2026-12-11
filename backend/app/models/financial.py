from sqlalchemy import Column, Date, DateTime, ForeignKey, Integer, Numeric, String, UniqueConstraint, func
from sqlalchemy.orm import relationship

from app.core.database import Base


class Mensalidade(Base):
    __tablename__ = "mensalidades"
    __table_args__ = (UniqueConstraint("aluno_id", "ano_referencia", "referencia", name="uq_mensalidade_aluno_ano_ref"),)

    id = Column(Integer, primary_key=True, index=True)
    aluno_id = Column(Integer, ForeignKey("alunos.id", ondelete="CASCADE"), nullable=False, index=True)
    matricula_id = Column(Integer, ForeignKey("matriculas.id", ondelete="SET NULL"))
    ano_referencia = Column(Integer, nullable=False)
    referencia = Column(String(20), nullable=False)
    valor = Column(Numeric(10, 2), nullable=False)
    valor_pago = Column(Numeric(10, 2))
    vencimento = Column(Date, nullable=False, index=True)
    data_pagamento = Column(Date)
    forma_pagamento = Column(String(40))
    situacao = Column(String(20), nullable=False, default="Aberto", index=True)  # Pago | Aberto | Atrasado | Cancelado
    observacoes = Column(String(255))
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    aluno = relationship("Aluno", back_populates="mensalidades")
    matricula = relationship("Matricula")
