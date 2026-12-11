from datetime import datetime, timezone
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session, joinedload

from app.core.audit import register_audit
from app.core.database import get_db
from app.core.security import (
    create_access_token,
    get_current_user,
    hash_password,
    require_permission,
    verify_password,
)
from app.models.auth import Perfil, PerfilPermissao, Permissao, Usuario
from app.schemas.auth import (
    LoginRequest,
    PerfilCreate,
    PerfilOut,
    PerfilPermissaoItem,
    PerfilPermissaoUpdate,
    TokenResponse,
    UsuarioCreate,
    UsuarioOut,
    UsuarioUpdate,
)

router = APIRouter(prefix="/api/auth", tags=["Módulo 14 - Autenticação, Usuários e Permissões"])


def _serialize_usuario(user: Usuario) -> UsuarioOut:
    return UsuarioOut(
        id=user.id,
        nome=user.nome,
        email=user.email,
        username=user.username,
        perfil_id=user.perfil_id,
        perfil_nome=user.perfil.nome if user.perfil else None,
        ativo=user.ativo,
        ultimo_login=user.ultimo_login,
        created_at=user.created_at,
    )


def _list_user_permissions(user: Usuario, db: Session) -> List[str]:
    if user.perfil and user.perfil.nome == "Administrador":
        all_perms = db.query(Permissao).all()
        return [f"{p.modulo}:{p.acao}" for p in all_perms]
    perms = []
    if user.perfil:
        for assoc in user.perfil.permissoes_associadas:
            if assoc.permitido and assoc.permissao:
                perms.append(f"{assoc.permissao.modulo}:{assoc.permissao.acao}")
    return perms


@router.post("/login", response_model=TokenResponse, summary="Autenticar usuário e gerar token JWT")
def login(payload: LoginRequest, request: Request, db: Session = Depends(get_db)):
    user = (
        db.query(Usuario)
        .options(
            joinedload(Usuario.perfil)
            .joinedload(Perfil.permissoes_associadas)
            .joinedload(PerfilPermissao.permissao)
        )
        .filter((Usuario.username == payload.username) | (Usuario.email == payload.username))
        .first()
    )
    if not user or not verify_password(payload.senha, user.senha_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuário ou senha incorretos.",
        )
    if not user.ativo:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Usuário inativo. Procure o administrador.",
        )

    user.ultimo_login = datetime.now(timezone.utc)
    db.commit()

    token = create_access_token(
        subject=str(user.id),
        extra={"perfil": user.perfil.nome if user.perfil else ""},
    )
    register_audit(
        db,
        usuario=user,
        modulo="auth",
        acao="login",
        entidade="Usuario",
        entidade_id=user.id,
        request=request,
    )
    return TokenResponse(
        access_token=token,
        usuario=_serialize_usuario(user),
        permissoes=_list_user_permissions(user, db),
    )


@router.get("/me", response_model=TokenResponse, summary="Retorna perfil e permissões do usuário logado")
def me(current_user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)):
    return TokenResponse(
        access_token="",
        usuario=_serialize_usuario(current_user),
        permissoes=_list_user_permissions(current_user, db),
    )


@router.get("/usuarios", response_model=List[UsuarioOut], summary="Listar usuários")
def listar_usuarios(
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permission("usuarios", "visualizar")),
):
    users = db.query(Usuario).options(joinedload(Usuario.perfil)).order_by(Usuario.nome.asc()).all()
    return [_serialize_usuario(u) for u in users]


@router.post("/usuarios", response_model=UsuarioOut, status_code=201, summary="Criar usuário")
def criar_usuario(
    payload: UsuarioCreate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permission("usuarios", "gerenciar")),
):
    if db.query(Usuario).filter((Usuario.username == payload.username) | (Usuario.email == payload.email)).first():
        raise HTTPException(status_code=400, detail="Username ou e-mail já cadastrado.")
    perfil = db.query(Perfil).filter(Perfil.id == payload.perfil_id).first()
    if not perfil:
        raise HTTPException(status_code=404, detail="Perfil não encontrado.")

    user = Usuario(
        nome=payload.nome,
        email=payload.email,
        username=payload.username,
        senha_hash=hash_password(payload.senha),
        perfil_id=payload.perfil_id,
        ativo=payload.ativo,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    register_audit(
        db, usuario=current_user, modulo="usuarios", acao="criar",
        entidade="Usuario", entidade_id=user.id, detalhes={"username": user.username}, request=request
    )
    return _serialize_usuario(user)


@router.put("/usuarios/{usuario_id}", response_model=UsuarioOut, summary="Atualizar usuário")
def atualizar_usuario(
    usuario_id: int,
    payload: UsuarioUpdate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permission("usuarios", "gerenciar")),
):
    user = db.query(Usuario).options(joinedload(Usuario.perfil)).filter(Usuario.id == usuario_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Usuário não encontrado.")

    if payload.nome is not None:
        user.nome = payload.nome
    if payload.email is not None:
        user.email = payload.email
    if payload.perfil_id is not None:
        user.perfil_id = payload.perfil_id
    if payload.ativo is not None:
        user.ativo = payload.ativo
    if payload.senha:
        user.senha_hash = hash_password(payload.senha)

    db.commit()
    db.refresh(user)
    register_audit(
        db, usuario=current_user, modulo="usuarios", acao="editar",
        entidade="Usuario", entidade_id=user.id, request=request
    )
    return _serialize_usuario(user)


@router.get("/perfis", response_model=List[PerfilOut], summary="Listar perfis")
def listar_perfis(
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permission("usuarios", "visualizar")),
):
    return db.query(Perfil).order_by(Perfil.id.asc()).all()


@router.post("/perfis", response_model=PerfilOut, status_code=201, summary="Criar novo perfil")
def criar_perfil(
    payload: PerfilCreate,
    request: Request,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permission("usuarios", "gerenciar")),
):
    if db.query(Perfil).filter(Perfil.nome == payload.nome).first():
        raise HTTPException(status_code=400, detail="Já existe um perfil com este nome.")
    perfil = Perfil(nome=payload.nome, descricao=payload.descricao, is_sistema=False)
    db.add(perfil)
    db.flush()
    for perm in db.query(Permissao).all():
        db.add(PerfilPermissao(perfil_id=perfil.id, permissao_id=perm.id, permitido=False))
    db.commit()
    db.refresh(perfil)
    register_audit(
        db, usuario=current_user, modulo="usuarios", acao="criar_perfil",
        entidade="Perfil", entidade_id=perfil.id, detalhes={"nome": perfil.nome}, request=request
    )
    return perfil


@router.get("/perfis/{perfil_id}/permissoes", response_model=List[PerfilPermissaoItem], summary="Listar permissões do perfil")
def listar_permissoes_perfil(
    perfil_id: int,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permission("usuarios", "visualizar")),
):
    perfil = db.query(Perfil).filter(Perfil.id == perfil_id).first()
    if not perfil:
        raise HTTPException(status_code=404, detail="Perfil não encontrado.")
    todas = db.query(Permissao).order_by(Permissao.modulo.asc(), Permissao.acao.asc()).all()
    assoc_map = {
        pp.permissao_id: pp.permitido
        for pp in db.query(PerfilPermissao).filter(PerfilPermissao.perfil_id == perfil_id).all()
    }
    return [
        PerfilPermissaoItem(
            permissao_id=p.id,
            modulo=p.modulo,
            acao=p.acao,
            descricao=p.descricao,
            permitido=True if perfil.nome == "Administrador" else assoc_map.get(p.id, False),
        )
        for p in todas
    ]


@router.put("/perfis/{perfil_id}/permissoes", summary="Atualizar matriz de permissões do perfil")
def atualizar_permissoes_perfil(
    perfil_id: int,
    itens: List[PerfilPermissaoUpdate],
    request: Request,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permission("usuarios", "gerenciar")),
):
    perfil = db.query(Perfil).filter(Perfil.id == perfil_id).first()
    if not perfil:
        raise HTTPException(status_code=404, detail="Perfil não encontrado.")
    if perfil.nome == "Administrador":
        raise HTTPException(status_code=400, detail="O perfil Administrador possui todas as permissões por padrão.")

    for item in itens:
        assoc = (
            db.query(PerfilPermissao)
            .filter(
                PerfilPermissao.perfil_id == perfil_id,
                PerfilPermissao.permissao_id == item.permissao_id,
            )
            .first()
        )
        if assoc:
            assoc.permitido = item.permitido
        else:
            db.add(
                PerfilPermissao(
                    perfil_id=perfil_id,
                    permissao_id=item.permissao_id,
                    permitido=item.permitido,
                )
            )
    db.commit()
    register_audit(
        db, usuario=current_user, modulo="usuarios", acao="atualizar_permissoes",
        entidade="Perfil", entidade_id=perfil_id, request=request
    )
    return {"mensagem": "Permissões atualizadas com sucesso."}
