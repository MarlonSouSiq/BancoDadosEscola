from datetime import date, datetime
from typing import List, Literal, Optional
from pydantic import BaseModel, ConfigDict, Field

ReferenciaType = Literal[
    "Matrícula", "Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
    "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"
]
FormaPagamentoType = Literal[
    "PIX", "Boleto", "Cartão de Crédito", "Cartão de Débito", "Dinheiro", "Transferência"
]
SituacaoMensalidadeType = Literal["Pago", "Aberto", "Atrasado", "Cancelado"]


class MensalidadeCreate(BaseModel):
    aluno_id: int
    matricula_id: Optional[int] = None
    ano_referencia: int = Field(..., ge=2000, le=2100)
    referencia: ReferenciaType
    valor: float = Field(..., ge=0)
    vencimento: date
    observacoes: Optional[str] = None


class CarneAnualCreate(BaseModel):
    aluno_id: int
    matricula_id: Optional[int] = None
    ano_referencia: int = Field(..., ge=2000, le=2100)
    valor_matricula: float = Field(..., ge=0)
    valor_mensalidade: float = Field(..., ge=0)
    dia_vencimento: int = Field(10, ge=1, le=28)
    incluir_matricula: bool = True
    mes_inicio: int = Field(1, ge=1, le=12)
    mes_fim: int = Field(12, ge=1, le=12)


class MensalidadePagamentoInput(BaseModel):
    data_pagamento: date
    forma_pagamento: FormaPagamentoType
    valor_pago: Optional[float] = Field(None, ge=0)
    observacoes: Optional[str] = None


class MensalidadeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    aluno_id: int
    aluno_nome: Optional[str] = None
    aluno_matricula: Optional[str] = None
    matricula_id: Optional[int] = None
    ano_referencia: int
    referencia: str
    valor: float
    valor_pago: Optional[float] = None
    vencimento: date
    data_pagamento: Optional[date] = None
    forma_pagamento: Optional[str] = None
    situacao: str
    observacoes: Optional[str] = None
    created_at: datetime
