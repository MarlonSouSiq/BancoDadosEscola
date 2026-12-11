from datetime import date
from typing import List, Literal, Optional
from pydantic import BaseModel, ConfigDict, Field


class NotaLancamentoInput(BaseModel):
    matricula_id: int
    disciplina_id: int
    nota_b1: Optional[float] = Field(None, ge=0, le=10)
    recuperacao_b1: Optional[float] = Field(None, ge=0, le=10)
    nota_b2: Optional[float] = Field(None, ge=0, le=10)
    recuperacao_b2: Optional[float] = Field(None, ge=0, le=10)
    nota_b3: Optional[float] = Field(None, ge=0, le=10)
    recuperacao_b3: Optional[float] = Field(None, ge=0, le=10)
    nota_b4: Optional[float] = Field(None, ge=0, le=10)
    recuperacao_b4: Optional[float] = Field(None, ge=0, le=10)
    recuperacao_final: Optional[float] = Field(None, ge=0, le=10)


class NotaOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    matricula_id: int
    disciplina_id: int
    disciplina_nome: Optional[str] = None
    disciplina_sigla: Optional[str] = None
    aluno_nome: Optional[str] = None
    aluno_matricula: Optional[str] = None
    nota_b1: Optional[float] = None
    recuperacao_b1: Optional[float] = None
    nota_final_b1: Optional[float] = None
    nota_b2: Optional[float] = None
    recuperacao_b2: Optional[float] = None
    nota_final_b2: Optional[float] = None
    nota_b3: Optional[float] = None
    recuperacao_b3: Optional[float] = None
    nota_final_b3: Optional[float] = None
    nota_b4: Optional[float] = None
    recuperacao_b4: Optional[float] = None
    nota_final_b4: Optional[float] = None
    nota_ano: Optional[float] = None
    recuperacao_final: Optional[float] = None
    nota_final_ano: Optional[float] = None
    resultado_final: str
    percentual_frequencia: Optional[float] = None


class ProgressaoResultOut(BaseModel):
    matricula_id: int
    aluno_id: int
    aluno_nome: str
    situacao_consolidada: str
    serie_anterior: str
    proxima_serie: Optional[str] = None
    novo_status_aluno: str
    mensagem: str


# --- Módulo 10: Frequência ---
class FrequenciaItemInput(BaseModel):
    matricula_id: int
    situacao: Literal["Presença", "Falta", "Falta Justificada"]
    observacao: Optional[str] = None


class AulaFrequenciaCreate(BaseModel):
    turma_id: int
    disciplina_id: int
    professor_id: Optional[int] = None
    data_aula: date
    quantidade_aulas: int = Field(1, ge=1, le=10)
    conteudo_ministrado: Optional[str] = None
    registros: List[FrequenciaItemInput]


class AulaOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    turma_id: int
    disciplina_id: int
    professor_id: Optional[int] = None
    data_aula: date
    quantidade_aulas: int
    conteudo_ministrado: Optional[str] = None
    disciplina_nome: Optional[str] = None
    turma_nome: Optional[str] = None


class FrequenciaMensalItemInput(BaseModel):
    matricula_id: int
    faltas: int = Field(..., ge=0)
    faltas_justificadas: int = Field(0, ge=0)
    observacao: Optional[str] = None


class FrequenciaMensalLancamentoCreate(BaseModel):
    turma_id: int
    disciplina_id: int
    professor_id: Optional[int] = None
    ano_letivo: int = Field(..., ge=2000, le=2100)
    mes: int = Field(..., ge=1, le=12)
    aulas_dadas: int = Field(20, ge=1, le=200)
    registros: List[FrequenciaMensalItemInput]


class FrequenciaMensalOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    turma_id: int
    disciplina_id: int
    matricula_id: int
    ano_letivo: int
    mes: int
    aulas_dadas: int
    faltas: int
    faltas_justificadas: int
    observacao: Optional[str] = None
    aluno_nome: Optional[str] = None
    aluno_matricula: Optional[str] = None


class FrequenciaResumoOut(BaseModel):
    matricula_id: int
    aluno_id: int
    aluno_nome: str
    aluno_matricula: str
    disciplina_id: int
    disciplina_nome: str
    meses_lancados: int = 0
    total_aulas: int
    total_presencas: int
    total_faltas: int
    total_faltas_justificadas: int
    percentual_frequencia: float
    situacao_frequencia: str  # Regular | Reprovado por Falta
