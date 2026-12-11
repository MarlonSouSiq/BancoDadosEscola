from datetime import date, datetime
from typing import List, Literal, Optional
from pydantic import BaseModel, ConfigDict, EmailStr, Field

TurnoType = Literal["Manhã", "Tarde", "Noite", "Integral"]
CursoStatusType = Literal["Ativo", "Inativo"]
TurmaStatusType = Literal["Aberta", "Encerrada", "Cancelada"]
DisciplinaTipoType = Literal["Técnica", "Núcleo Comum"]
DisciplinaStatusType = Literal["Ativa", "Inativa"]


# --- Módulo 1: Cursos ---
class CursoBase(BaseModel):
    nome: str = Field(..., min_length=2, max_length=150)
    sigla: str = Field(..., min_length=2, max_length=20)
    descricao: Optional[str] = None
    duracao_anos: int = Field(3, ge=1, le=10)
    turno: TurnoType
    carga_horaria_total: int = Field(..., gt=0)
    status: CursoStatusType = "Ativo"


class CursoCreate(CursoBase):
    pass


class CursoUpdate(BaseModel):
    nome: Optional[str] = Field(None, min_length=2, max_length=150)
    sigla: Optional[str] = Field(None, min_length=2, max_length=20)
    descricao: Optional[str] = None
    duracao_anos: Optional[int] = Field(None, ge=1, le=10)
    turno: Optional[TurnoType] = None
    carga_horaria_total: Optional[int] = Field(None, gt=0)
    status: Optional[CursoStatusType] = None


class CursoOut(CursoBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime


# --- Módulo 2: Séries ---
class SerieBase(BaseModel):
    curso_id: int
    nome: str = Field(..., min_length=2, max_length=80)
    ordem: int = Field(..., ge=1, le=10)


class SerieCreate(SerieBase):
    pass


class SerieUpdate(BaseModel):
    curso_id: Optional[int] = None
    nome: Optional[str] = Field(None, min_length=2, max_length=80)
    ordem: Optional[int] = Field(None, ge=1, le=10)


class SerieOut(SerieBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    curso_nome: Optional[str] = None
    curso_sigla: Optional[str] = None


# --- Módulo 3: Turmas ---
class TurmaBase(BaseModel):
    curso_id: int
    serie_id: int
    ano_letivo: int = Field(..., ge=2000, le=2100)
    nome: Optional[str] = Field(None, max_length=60)
    turno: TurnoType
    max_alunos: int = Field(40, gt=0)
    status: TurmaStatusType = "Aberta"


class TurmaCreate(TurmaBase):
    pass


class TurmaUpdate(BaseModel):
    nome: Optional[str] = Field(None, max_length=60)
    turno: Optional[TurnoType] = None
    max_alunos: Optional[int] = Field(None, gt=0)
    status: Optional[TurmaStatusType] = None


class TurmaOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    curso_id: int
    serie_id: int
    ano_letivo: int
    nome: str
    turno: str
    max_alunos: int
    status: str
    curso_nome: Optional[str] = None
    serie_nome: Optional[str] = None
    total_alunos: int = 0


class TurmaDisciplinaAssign(BaseModel):
    disciplina_id: int
    professor_id: Optional[int] = None


class TurmaDisciplinaOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    turma_id: int
    disciplina_id: int
    professor_id: Optional[int] = None
    disciplina_nome: Optional[str] = None
    disciplina_sigla: Optional[str] = None
    professor_nome: Optional[str] = None


class TurmaAlunoOut(BaseModel):
    matricula_id: int
    aluno_id: int
    matricula: str
    nome_completo: str
    nome_social: Optional[str] = None
    cpf: str
    telefone: Optional[str] = None
    whatsapp: Optional[str] = None
    email: Optional[str] = None
    data_matricula: date
    status_matricula: str
    situacao_final: Optional[str] = None


# --- Módulo 6: Disciplinas ---
class DisciplinaBase(BaseModel):
    curso_id: int
    serie_id: int
    nome: str = Field(..., min_length=2, max_length=150)
    sigla: str = Field(..., min_length=2, max_length=20)
    carga_horaria: int = Field(..., gt=0)
    tipo: DisciplinaTipoType
    status: DisciplinaStatusType = "Ativa"


class DisciplinaCreate(DisciplinaBase):
    pass


class DisciplinaUpdate(BaseModel):
    curso_id: Optional[int] = None
    serie_id: Optional[int] = None
    nome: Optional[str] = Field(None, min_length=2, max_length=150)
    sigla: Optional[str] = Field(None, min_length=2, max_length=20)
    carga_horaria: Optional[int] = Field(None, gt=0)
    tipo: Optional[DisciplinaTipoType] = None
    status: Optional[DisciplinaStatusType] = None


class DisciplinaOut(DisciplinaBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    curso_nome: Optional[str] = None
    serie_nome: Optional[str] = None


# --- Módulo 7: Conteúdo Programático ---
class ConteudoVersaoOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    versao: int
    conteudo_programatico: str
    objetivos: str
    competencias: str
    habilidades: str
    justificativa_alteracao: Optional[str] = None
    criado_por_nome: Optional[str] = None
    created_at: datetime


class ConteudoCreateOrVersion(BaseModel):
    disciplina_id: int
    ano_letivo: int = Field(..., ge=2000, le=2100)
    conteudo_programatico: str = Field(..., min_length=3)
    objetivos: str = Field(..., min_length=3)
    competencias: str = Field(..., min_length=3)
    habilidades: str = Field(..., min_length=3)
    justificativa_alteracao: Optional[str] = None


class ConteudoUpdateAtual(BaseModel):
    conteudo_programatico: str = Field(..., min_length=3)
    objetivos: str = Field(..., min_length=3)
    competencias: str = Field(..., min_length=3)
    habilidades: str = Field(..., min_length=3)
    justificativa_alteracao: Optional[str] = None


class ConteudoOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    disciplina_id: int
    disciplina_nome: Optional[str] = None
    ano_letivo: int
    versao_atual: int
    versoes: List[ConteudoVersaoOut] = []


# --- Módulo 8: Professores ---
class ProfessorBase(BaseModel):
    nome: str = Field(..., min_length=2, max_length=150)
    cpf: str = Field(..., min_length=11, max_length=14)
    formacao: str = Field(..., min_length=2, max_length=150)
    telefone: Optional[str] = None
    email: EmailStr
    especialidade: str = Field(..., min_length=2, max_length=150)
    ativo: bool = True


class ProfessorCreate(ProfessorBase):
    criar_usuario: bool = False
    senha_inicial: Optional[str] = None


class ProfessorUpdate(BaseModel):
    nome: Optional[str] = None
    formacao: Optional[str] = None
    telefone: Optional[str] = None
    email: Optional[EmailStr] = None
    especialidade: Optional[str] = None
    ativo: Optional[bool] = None


class ProfessorOut(ProfessorBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    usuario_id: Optional[int] = None
    created_at: datetime
