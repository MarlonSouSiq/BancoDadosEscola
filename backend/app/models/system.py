from sqlalchemy import BigInteger, Column, DateTime, ForeignKey, Integer, JSON, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB

from app.core.database import Base


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    usuario_id = Column(Integer, ForeignKey("usuarios.id", ondelete="SET NULL"))
    usuario_nome = Column(String(150))
    modulo = Column(String(60), nullable=False)
    acao = Column(String(60), nullable=False)
    entidade = Column(String(80))
    entidade_id = Column(String(60))
    detalhes = Column(JSON().with_variant(JSONB(), "postgresql"))
    ip_address = Column(String(60))
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False, index=True)


class BackupRegistro(Base):
    __tablename__ = "backup_registros"

    id = Column(Integer, primary_key=True, index=True)
    nome_arquivo = Column(String(255), nullable=False)
    caminho_arquivo = Column(String(500), nullable=False)
    tipo = Column(String(30), nullable=False)  # Automatico | Manual
    tamanho_bytes = Column(BigInteger)
    status = Column(String(20), nullable=False)  # Sucesso | Erro
    mensagem = Column(Text)
    criado_por_id = Column(Integer, ForeignKey("usuarios.id", ondelete="SET NULL"))
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)


class ConfiguracaoSistema(Base):
    __tablename__ = "configuracoes_sistema"

    chave = Column(String(100), primary_key=True)
    valor = Column(Text, nullable=False)
    descricao = Column(String(255))
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
