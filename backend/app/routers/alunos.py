from datetime import date
from pathlib import Path
from typing import List, Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session, joinedload

from app.core.audit import register_audit
from app.core.config import settings
from app.core.database import get_db
from app.core.security import hash_password, require_permission
from app.core.storage import save_local_file, sync_to_supabase_storage
from app.models.academic import Turma
from app.models.auth import Perfil, Usuario
from app.models.student import Aluno, AlunoDocumento, AlunoResponsavel, Endereco, Matricula, Responsavel
from app.schemas.student import (
    AlunoCreate,
    AlunoDocumentoOut,
    AlunoOut,
    AlunoUpdate,
    EnderecoSchema,
    ResponsavelSchema,
)

router = APIRouter(prefix="/api/alunos", tags=["Módulo 4 - Alunos e Documentos"])


def _gerar_numero_matricula(db: Session, ano: int) -> str:
    prefixo = str(ano)
    ultimo = (
        db.query(Aluno)
        .filter(Aluno.matricula.like(f"{prefixo}%"))
        .order_by(Aluno.matricula.desc())
        .first()
    )
    if not ultimo:
        return f"{prefixo}0001"
    try:
        seq = int(ultimo.matricula[4:]) + 1
    except ValueError:
        seq = db.query(Aluno).count() + 1
    return f"{prefixo}{seq:04d}"


def _serialize_aluno(a: Aluno) -> AlunoOut:
    return AlunoOut(
        id=a.id,
        matricula=a.matricula,
        nome_completo=a.nome_completo,
        nome_social=a.nome_social,
        cpf=a.cpf,
        rg=a.rg,
        sexo=a.sexo,
        data_nascimento=a.data_nascimento,
        foto_path=a.foto_path,
        telefone=a.telefone,
        whatsapp=a.whatsapp,
        email=a.email,
        turma_ingresso_id=a.turma_ingresso_id,
        turma_ingresso_nome=a.turma_ingresso.nome if a.turma_ingresso else None,
        data_matricula=a.data_matricula,
        status=a.status,
        endereco=EnderecoSchema.model_validate(a.endereco) if a.endereco else None,
        responsaveis=[
            ResponsavelSchema(
                tipo_vinculo=ar.tipo_vinculo,
                nome=ar.responsavel.nome,
                telefone=ar.responsavel.telefone,
                cpf=ar.responsavel.cpf,
            )
            for ar in a.responsaveis_associados
            if ar.responsavel
        ],
        documentos=[AlunoDocumentoOut.model_validate(doc) for doc in a.documentos],
        created_at=a.created_at,
    )


def _sync_responsaveis(db: Session, aluno_id: int, responsaveis: List[ResponsavelSchema]) -> None:
    db.query(AlunoResponsavel).filter(AlunoResponsavel.aluno_id == aluno_id).delete()
    for r in responsaveis:
        resp = Responsavel(nome=r.nome, telefone=r.telefone, cpf=r.cpf)
        db.add(resp)
        db.flush()
        db.add(
            AlunoResponsavel(
                aluno_id=aluno_id,
                responsavel_id=resp.id,
                tipo_vinculo=r.tipo_vinculo,
            )
        )


@router.get("", response_model=List[AlunoOut], summary="Consultar alunos")
def listar_alunos(
    busca: Optional[str] = None,
    status: Optional[str] = None,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permission("alunos", "visualizar")),
):
    q = db.query(Aluno).options(
        joinedload(Aluno.endereco),
        joinedload(Aluno.turma_ingresso),
        joinedload(Aluno.responsaveis_associados).joinedload(AlunoResponsavel.responsavel),
        joinedload(Aluno.documentos),
    )
    if status:
        q = q.filter(Aluno.status == status)
    if busca:
        termo = f"%{busca}%"
        q = q.filter(
            (Aluno.nome_completo.ilike(termo))
            | (Aluno.matricula.ilike(termo))
            | (Aluno.cpf.ilike(termo))
        )
    return [_serialize_aluno(a) for a in q.order_by(Aluno.nome_completo.asc()).all()]


@router.get("/{aluno_id}", response_model=AlunoOut, summary="Detalhar aluno")
def obter_aluno(
    aluno_id: int,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permission("alunos", "visualizar")),
):
    aluno = (
        db.query(Aluno)
        .options(
            joinedload(Aluno.endereco),
            joinedload(Aluno.turma_ingresso),
            joinedload(Aluno.responsaveis_associados).joinedload(AlunoResponsavel.responsavel),
            joinedload(Aluno.documentos),
        )
        .filter(Aluno.id == aluno_id)
        .first()
    )
    if not aluno:
        raise HTTPException(status_code=404, detail="Aluno não encontrado.")
    return _serialize_aluno(aluno)


@router.post("", response_model=AlunoOut, status_code=201, summary="Cadastrar aluno completo")
def criar_aluno(
    payload: AlunoCreate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permission("alunos", "criar")),
):
    if db.query(Aluno).filter(Aluno.cpf == payload.cpf).first():
        raise HTTPException(status_code=400, detail="Já existe um aluno cadastrado com este CPF.")

    data_mat = payload.data_matricula or date.today()
    num_matricula = _gerar_numero_matricula(db, data_mat.year)

    endereco_id = None
    if payload.endereco:
        end = Endereco(**payload.endereco.model_dump())
        db.add(end)
        db.flush()
        endereco_id = end.id

    usuario_id = None
    if payload.criar_usuario and payload.email:
        perfil_aluno = db.query(Perfil).filter(Perfil.nome == "Aluno").first()
        if perfil_aluno and not db.query(Usuario).filter(Usuario.email == payload.email).first():
            user = Usuario(
                nome=payload.nome_completo,
                email=payload.email,
                username=num_matricula,
                senha_hash=hash_password(payload.senha_inicial or "aluno123"),
                perfil_id=perfil_aluno.id,
                ativo=True,
            )
            db.add(user)
            db.flush()
            usuario_id = user.id

    aluno = Aluno(
        matricula=num_matricula,
        nome_completo=payload.nome_completo,
        nome_social=payload.nome_social,
        cpf=payload.cpf,
        rg=payload.rg,
        sexo=payload.sexo,
        data_nascimento=payload.data_nascimento,
        telefone=payload.telefone,
        whatsapp=payload.whatsapp,
        email=payload.email,
        endereco_id=endereco_id,
        turma_ingresso_id=payload.turma_ingresso_id,
        data_matricula=data_mat,
        status=payload.status,
        usuario_id=usuario_id,
    )
    db.add(aluno)
    db.flush()

    if payload.responsaveis:
        _sync_responsaveis(db, aluno.id, payload.responsaveis)

    # Se turma_ingresso_id foi informada, abre automaticamente a matrícula escolar
    if payload.turma_ingresso_id:
        turma = db.query(Turma).filter(Turma.id == payload.turma_ingresso_id).first()
        if turma:
            db.add(
                Matricula(
                    aluno_id=aluno.id,
                    curso_id=turma.curso_id,
                    serie_id=turma.serie_id,
                    turma_id=turma.id,
                    ano_letivo=turma.ano_letivo,
                    data_matricula=data_mat,
                    status="Ativa",
                    situacao_final="Cursando",
                )
            )

    db.commit()
    register_audit(
        db, usuario=current_user, modulo="alunos", acao="criar",
        entidade="Aluno", entidade_id=aluno.id, detalhes={"matricula": num_matricula}, request=request
    )
    return obter_aluno(aluno.id, db, current_user)


@router.put("/{aluno_id}", response_model=AlunoOut, summary="Editar aluno")
def atualizar_aluno(
    aluno_id: int,
    payload: AlunoUpdate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permission("alunos", "editar")),
):
    aluno = db.query(Aluno).filter(Aluno.id == aluno_id).first()
    if not aluno:
        raise HTTPException(status_code=404, detail="Aluno não encontrado.")

    updates = payload.model_dump(exclude_unset=True, exclude={"endereco", "responsaveis"})
    for k, v in updates.items():
        setattr(aluno, k, v)

    if payload.endereco is not None:
        if aluno.endereco:
            for k, v in payload.endereco.model_dump().items():
                setattr(aluno.endereco, k, v)
        else:
            end = Endereco(**payload.endereco.model_dump())
            db.add(end)
            db.flush()
            aluno.endereco_id = end.id

    if payload.responsaveis is not None:
        _sync_responsaveis(db, aluno.id, payload.responsaveis)

    db.commit()
    register_audit(
        db, usuario=current_user, modulo="alunos", acao="editar",
        entidade="Aluno", entidade_id=aluno_id, request=request
    )
    return obter_aluno(aluno_id, db, current_user)


@router.delete("/{aluno_id}", summary="Excluir aluno")
def excluir_aluno(
    aluno_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permission("alunos", "excluir")),
):
    aluno = db.query(Aluno).filter(Aluno.id == aluno_id).first()
    if not aluno:
        raise HTTPException(status_code=404, detail="Aluno não encontrado.")
    db.delete(aluno)
    db.commit()
    register_audit(
        db, usuario=current_user, modulo="alunos", acao="excluir",
        entidade="Aluno", entidade_id=aluno_id, request=request
    )
    return {"mensagem": "Aluno excluído com sucesso."}


@router.post("/{aluno_id}/foto", response_model=AlunoOut, summary="Enviar foto do aluno")
async def upload_foto_aluno(
    aluno_id: int,
    request: Request,
    arquivo: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permission("alunos", "editar")),
):
    aluno = db.query(Aluno).filter(Aluno.id == aluno_id).first()
    if not aluno:
        raise HTTPException(status_code=404, detail="Aluno não encontrado.")

    content = await arquivo.read()
    rel_path, _ = save_local_file(content, "fotos", arquivo.filename or "foto.jpg")
    sync_to_supabase_storage(content, rel_path, arquivo.content_type)
    aluno.foto_path = f"/uploads/{rel_path}"
    db.commit()
    register_audit(
        db, usuario=current_user, modulo="alunos", acao="upload_foto",
        entidade="Aluno", entidade_id=aluno_id, request=request
    )
    return obter_aluno(aluno_id, db, current_user)


@router.post("/{aluno_id}/documentos", response_model=AlunoDocumentoOut, status_code=201, summary="Upload de documento do aluno")
async def upload_documento_aluno(
    aluno_id: int,
    request: Request,
    tipo_documento: str = Form(...),
    arquivo: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permission("alunos", "editar")),
):
    aluno = db.query(Aluno).filter(Aluno.id == aluno_id).first()
    if not aluno:
        raise HTTPException(status_code=404, detail="Aluno não encontrado.")

    content = await arquivo.read()
    rel_path, _ = save_local_file(content, f"alunos/{aluno.matricula}", arquivo.filename or "documento.pdf")
    sync_to_supabase_storage(content, rel_path, arquivo.content_type)

    doc = AlunoDocumento(
        aluno_id=aluno.id,
        tipo_documento=tipo_documento,
        nome_arquivo=arquivo.filename or "documento",
        caminho_arquivo=rel_path,
        mime_type=arquivo.content_type,
        tamanho_bytes=len(content),
        enviado_por_id=current_user.id,
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)
    register_audit(
        db, usuario=current_user, modulo="alunos", acao="upload_documento",
        entidade="AlunoDocumento", entidade_id=doc.id,
        detalhes={"aluno_id": aluno_id, "tipo": tipo_documento, "arquivo": doc.nome_arquivo}, request=request
    )
    return doc


@router.get("/{aluno_id}/documentos/{doc_id}/download", summary="Download de documento do aluno")
def download_documento_aluno(
    aluno_id: int,
    doc_id: int,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permission("alunos", "visualizar")),
):
    doc = (
        db.query(AlunoDocumento)
        .filter(AlunoDocumento.id == doc_id, AlunoDocumento.aluno_id == aluno_id)
        .first()
    )
    if not doc:
        raise HTTPException(status_code=404, detail="Documento não encontrado.")
    full_path = settings.uploads_dir / Path(doc.caminho_arquivo)
    if not full_path.exists():
        raise HTTPException(status_code=404, detail="Arquivo físico não encontrado no servidor.")
    return FileResponse(path=full_path, filename=doc.nome_arquivo, media_type=doc.mime_type or "application/octet-stream")
