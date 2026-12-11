from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, EmailStr, Field


class PermissaoOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    modulo: str
    acao: str
    descricao: Optional[str] = None


class PerfilPermissaoItem(BaseModel):
    permissao_id: int
    modulo: str
    acao: str
    descricao: Optional[str] = None
    permitido: bool


class PerfilOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    nome: str
    descricao: Optional[str] = None
    is_sistema: bool


class PerfilCreate(BaseModel):
    nome: str = Field(..., min_length=2, max_length=60)
    descricao: Optional[str] = None


class PerfilPermissaoUpdate(BaseModel):
    permissao_id: int
    permitido: bool


class UsuarioBase(BaseModel):
    nome: str = Field(..., min_length=2, max_length=150)
    email: EmailStr
    username: str = Field(..., min_length=3, max_length=80)
    perfil_id: int
    ativo: bool = True


class UsuarioCreate(UsuarioBase):
    senha: str = Field(..., min_length=6, max_length=128)


class UsuarioUpdate(BaseModel):
    nome: Optional[str] = Field(None, min_length=2, max_length=150)
    email: Optional[EmailStr] = None
    perfil_id: Optional[int] = None
    ativo: Optional[bool] = None
    senha: Optional[str] = Field(None, min_length=6, max_length=128)


class UsuarioOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    nome: str
    email: str
    username: str
    perfil_id: int
    perfil_nome: Optional[str] = None
    ativo: bool
    ultimo_login: Optional[datetime] = None
    created_at: datetime


class LoginRequest(BaseModel):
    username: str
    senha: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    usuario: UsuarioOut
    permissoes: List[str] = []
