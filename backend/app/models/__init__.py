from app.models.auth import Perfil, PerfilPermissao, Permissao, Usuario
from app.models.academic import (
    ConteudoProgramatico,
    ConteudoProgramaticoVersao,
    Curso,
    Disciplina,
    Professor,
    Serie,
    Turma,
    TurmaDisciplina,
)
from app.models.student import (
    Aluno,
    AlunoDocumento,
    AlunoResponsavel,
    Endereco,
    Matricula,
    Responsavel,
)
from app.models.grading import Aula, Frequencia, FrequenciaMensal, Nota
from app.models.financial import Mensalidade
from app.models.system import AuditLog, BackupRegistro, ConfiguracaoSistema

__all__ = [
    "Perfil",
    "Permissao",
    "PerfilPermissao",
    "Usuario",
    "Curso",
    "Serie",
    "Turma",
    "Disciplina",
    "Professor",
    "TurmaDisciplina",
    "ConteudoProgramatico",
    "ConteudoProgramaticoVersao",
    "Endereco",
    "Responsavel",
    "Aluno",
    "AlunoResponsavel",
    "AlunoDocumento",
    "Matricula",
    "Nota",
    "Aula",
    "Frequencia",
    "FrequenciaMensal",
    "Mensalidade",
    "AuditLog",
    "BackupRegistro",
    "ConfiguracaoSistema",
]
