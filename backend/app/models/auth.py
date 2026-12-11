from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, UniqueConstraint, func
from sqlalchemy.orm import relationship

from app.core.database import Base


class Perfil(Base):
    __tablename__ = "perfis"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(60), nullable=False, unique=True)
    descricao = Column(String(255))
    is_sistema = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    usuarios = relationship("Usuario", back_populates="perfil")
    permissoes_associadas = relationship(
        "PerfilPermissao",
        back_populates="perfil",
        cascade="all, delete-orphan",
    )


class Permissao(Base):
    __tablename__ = "permissoes"
    __table_args__ = (UniqueConstraint("modulo", "acao", name="uq_permissoes_modulo_acao"),)

    id = Column(Integer, primary_key=True, index=True)
    modulo = Column(String(60), nullable=False)
    acao = Column(String(40), nullable=False)
    descricao = Column(String(255))

    perfis_associados = relationship("PerfilPermissao", back_populates="permissao", cascade="all, delete-orphan")


class PerfilPermissao(Base):
    __tablename__ = "perfil_permissoes"

    perfil_id = Column(Integer, ForeignKey("perfis.id", ondelete="CASCADE"), primary_key=True)
    permissao_id = Column(Integer, ForeignKey("permissoes.id", ondelete="CASCADE"), primary_key=True)
    permitido = Column(Boolean, nullable=False, default=True)

    perfil = relationship("Perfil", back_populates="permissoes_associadas")
    permissao = relationship("Permissao", back_populates="perfis_associados")


class Usuario(Base):
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(150), nullable=False)
    email = Column(String(150), nullable=False, unique=True, index=True)
    username = Column(String(80), nullable=False, unique=True, index=True)
    senha_hash = Column(String(255), nullable=False)
    perfil_id = Column(Integer, ForeignKey("perfis.id"), nullable=False)
    ativo = Column(Boolean, nullable=False, default=True)
    ultimo_login = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    perfil = relationship("Perfil", back_populates="usuarios")
