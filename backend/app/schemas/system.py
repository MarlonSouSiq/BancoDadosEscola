from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, ConfigDict


class AuditLogOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    usuario_id: Optional[int] = None
    usuario_nome: Optional[str] = None
    modulo: str
    acao: str
    entidade: Optional[str] = None
    entidade_id: Optional[str] = None
    detalhes: Optional[Dict[str, Any]] = None
    ip_address: Optional[str] = None
    created_at: datetime


class BackupRegistroOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    nome_arquivo: str
    caminho_arquivo: str
    tipo: str
    tamanho_bytes: Optional[int] = None
    status: str
    mensagem: Optional[str] = None
    created_at: datetime


class ConfiguracaoOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    chave: str
    valor: str
    descricao: Optional[str] = None
    updated_at: datetime


class ConfiguracaoUpdateItem(BaseModel):
    chave: str
    valor: str


class DashboardResumoOut(BaseModel):
    total_alunos: int
    total_cursos: int
    total_turmas: int
    alunos_aprovados: int
    alunos_reprovados: int
    inadimplentes: int
    receita_mensal: float
    receita_prevista_mes: float
    grafico_academico: List[Dict[str, Any]]
    grafico_financeiro: List[Dict[str, Any]]
    alunos_por_curso: List[Dict[str, Any]]
