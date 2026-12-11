from datetime import date, datetime
from typing import List, Literal, Optional
from pydantic import BaseModel, ConfigDict, EmailStr, Field

AlunoStatusType = Literal["Matriculado", "Transferido", "Trancado", "Evadido", "Formado"]
SexoType = Literal["Masculino", "Feminino", "Outro", "Não informado"]
MatriculaStatusType = Literal[
    "Ativa", "Rematriculada", "Transferida", "Trancada", "Cancelada", "Concluida", "Reprovada"
]


class EnderecoSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    cep: Optional[str] = None
    logradouro: Optional[str] = None
    numero: Optional[str] = None
    complemento: Optional[str] = None
    bairro: Optional[str] = None
    cidade: Optional[str] = None
    estado: Optional[str] = Field(None, max_length=2)


class ResponsavelSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    tipo_vinculo: Literal["Pai", "Mãe", "Responsável Financeiro"]
    nome: str = Field(..., min_length=2, max_length=150)
    telefone: Optional[str] = None
    cpf: Optional[str] = None


class AlunoDocumentoOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    aluno_id: int
    tipo_documento: str
    nome_arquivo: str
    caminho_arquivo: str
    mime_type: Optional[str] = None
    tamanho_bytes: Optional[int] = None
    created_at: datetime


class AlunoBase(BaseModel):
    nome_completo: str = Field(..., min_length=2, max_length=150)
    nome_social: Optional[str] = None
    cpf: str = Field(..., min_length=11, max_length=14)
    rg: Optional[str] = None
    sexo: Optional[SexoType] = "Não informado"
    data_nascimento: date
    telefone: Optional[str] = None
    whatsapp: Optional[str] = None
    email: Optional[EmailStr] = None
    turma_ingresso_id: Optional[int] = None
    data_matricula: Optional[date] = None
    status: AlunoStatusType = "Matriculado"


class AlunoCreate(AlunoBase):
    endereco: Optional[EnderecoSchema] = None
    responsaveis: List[ResponsavelSchema] = []
    criar_usuario: bool = False
    senha_inicial: Optional[str] = None


class AlunoUpdate(BaseModel):
    nome_completo: Optional[str] = None
    nome_social: Optional[str] = None
    cpf: Optional[str] = None
    rg: Optional[str] = None
    sexo: Optional[SexoType] = None
    data_nascimento: Optional[date] = None
    telefone: Optional[str] = None
    whatsapp: Optional[str] = None
    email: Optional[EmailStr] = None
    turma_ingresso_id: Optional[int] = None
    status: Optional[AlunoStatusType] = None
    endereco: Optional[EnderecoSchema] = None
    responsaveis: Optional[List[ResponsavelSchema]] = None


class AlunoOut(AlunoBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    matricula: str
    foto_path: Optional[str] = None
    endereco: Optional[EnderecoSchema] = None
    responsaveis: List[ResponsavelSchema] = []
    documentos: List[AlunoDocumentoOut] = []
    turma_ingresso_nome: Optional[str] = None
    created_at: datetime


# --- Módulo 5: Matrículas ---
class MatriculaCreate(BaseModel):
    aluno_id: int
    turma_id: int
    data_matricula: Optional[date] = None
    observacoes: Optional[str] = None
    gerar_mensalidades: bool = False
    valor_mensalidade: Optional[float] = None


class MatriculaRematricula(BaseModel):
    nova_turma_id: int
    observacoes: Optional[str] = None


class MatriculaStatusChange(BaseModel):
    status: Literal["Transferida", "Trancada", "Cancelada", "Ativa"]
    observacoes: Optional[str] = None


class MatriculaOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    aluno_id: int
    aluno_nome: Optional[str] = None
    aluno_matricula: Optional[str] = None
    curso_id: int
    curso_nome: Optional[str] = None
    serie_id: int
    serie_nome: Optional[str] = None
    serie_ordem: Optional[int] = None
    turma_id: int
    turma_nome: Optional[str] = None
    ano_letivo: int
    data_matricula: date
    status: str
    situacao_final: Optional[str] = None
    observacoes: Optional[str] = None
    created_at: datetime
