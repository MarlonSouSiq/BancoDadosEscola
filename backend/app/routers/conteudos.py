from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session, joinedload

from app.core.audit import register_audit
from app.core.database import get_db
from app.core.security import require_permission
from app.models.academic import ConteudoProgramatico, ConteudoProgramaticoVersao, Disciplina
from app.models.auth import Usuario
from app.schemas.academic import (
    ConteudoCreateOrVersion,
    ConteudoOut,
    ConteudoUpdateAtual,
    ConteudoVersaoOut,
)

router = APIRouter(prefix="/api/conteudos", tags=["Módulo 7 - Conteúdo Programático"])


def _serialize_conteudo(c: ConteudoProgramatico) -> ConteudoOut:
    return ConteudoOut(
        id=c.id,
        disciplina_id=c.disciplina_id,
        disciplina_nome=c.disciplina.nome if c.disciplina else None,
        ano_letivo=c.ano_letivo,
        versao_atual=c.versao_atual,
        versoes=[
            ConteudoVersaoOut(
                id=v.id,
                versao=v.versao,
                conteudo_programatico=v.conteudo_programatico,
                objetivos=v.objetivos,
                competencias=v.competencias,
                habilidades=v.habilidades,
                justificativa_alteracao=v.justificativa_alteracao,
                criado_por_nome=v.criado_por.nome if v.criado_por else None,
                created_at=v.created_at,
            )
            for v in c.versoes
        ],
    )


@router.get("", response_model=List[ConteudoOut], summary="Consultar conteúdos programáticos e versões")
def listar_conteudos(
    disciplina_id: Optional[int] = None,
    ano_letivo: Optional[int] = None,
    db: Session = Depends(get_db),
    _: Usuario = Depends(require_permission("conteudos", "visualizar")),
):
    q = db.query(ConteudoProgramatico).options(
        joinedload(ConteudoProgramatico.disciplina),
        joinedload(ConteudoProgramatico.versoes).joinedload(ConteudoProgramaticoVersao.criado_por),
    )
    if disciplina_id:
        q = q.filter(ConteudoProgramatico.disciplina_id == disciplina_id)
    if ano_letivo:
        q = q.filter(ConteudoProgramatico.ano_letivo == ano_letivo)
    return [_serialize_conteudo(c) for c in q.order_by(ConteudoProgramatico.ano_letivo.desc()).all()]


@router.post("", response_model=ConteudoOut, status_code=201, summary="Inserir ou criar nova versão do conteúdo programático")
def criar_ou_versionar_conteudo(
    payload: ConteudoCreateOrVersion,
    request: Request,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permission("conteudos", "criar")),
):
    if not db.query(Disciplina).filter(Disciplina.id == payload.disciplina_id).first():
        raise HTTPException(status_code=404, detail="Disciplina não encontrada.")

    cp = (
        db.query(ConteudoProgramatico)
        .filter(
            ConteudoProgramatico.disciplina_id == payload.disciplina_id,
            ConteudoProgramatico.ano_letivo == payload.ano_letivo,
        )
        .first()
    )
    if cp is None:
        cp = ConteudoProgramatico(
            disciplina_id=payload.disciplina_id,
            ano_letivo=payload.ano_letivo,
            versao_atual=1,
        )
        db.add(cp)
        db.flush()
        nova_versao_num = 1
    else:
        nova_versao_num = cp.versao_atual + 1
        cp.versao_atual = nova_versao_num

    versao = ConteudoProgramaticoVersao(
        conteudo_id=cp.id,
        versao=nova_versao_num,
        conteudo_programatico=payload.conteudo_programatico,
        objetivos=payload.objetivos,
        competencias=payload.competencias,
        habilidades=payload.habilidades,
        justificativa_alteracao=payload.justificativa_alteracao or f"Versão {nova_versao_num}",
        criado_por_id=current_user.id,
    )
    db.add(versao)
    db.commit()

    cp = (
        db.query(ConteudoProgramatico)
        .options(
            joinedload(ConteudoProgramatico.disciplina),
            joinedload(ConteudoProgramatico.versoes).joinedload(ConteudoProgramaticoVersao.criado_por),
        )
        .filter(ConteudoProgramatico.id == cp.id)
        .first()
    )
    register_audit(
        db, usuario=current_user, modulo="conteudos", acao="versionar",
        entidade="ConteudoProgramatico", entidade_id=cp.id,
        detalhes={"versao": nova_versao_num}, request=request
    )
    return _serialize_conteudo(cp)


@router.put("/{conteudo_id}", response_model=ConteudoOut, summary="Editar gerando nova versão preservando histórico")
def editar_gerando_versao(
    conteudo_id: int,
    payload: ConteudoUpdateAtual,
    request: Request,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(require_permission("conteudos", "editar")),
):
    cp = db.query(ConteudoProgramatico).filter(ConteudoProgramatico.id == conteudo_id).first()
    if not cp:
        raise HTTPException(status_code=404, detail="Conteúdo programático não encontrado.")
    nova_versao = cp.versao_atual + 1
    cp.versao_atual = nova_versao
    db.add(
        ConteudoProgramaticoVersao(
            conteudo_id=cp.id,
            versao=nova_versao,
            conteudo_programatico=payload.conteudo_programatico,
            objetivos=payload.objetivos,
            competencias=payload.competencias,
            habilidades=payload.habilidades,
            justificativa_alteracao=payload.justificativa_alteracao or f"Edição v{nova_versao}",
            criado_por_id=current_user.id,
        )
    )
    db.commit()
    cp = (
        db.query(ConteudoProgramatico)
        .options(
            joinedload(ConteudoProgramatico.disciplina),
            joinedload(ConteudoProgramatico.versoes).joinedload(ConteudoProgramaticoVersao.criado_por),
        )
        .filter(ConteudoProgramatico.id == conteudo_id)
        .first()
    )
    register_audit(
        db, usuario=current_user, modulo="conteudos", acao="editar",
        entidade="ConteudoProgramatico", entidade_id=conteudo_id,
        detalhes={"versao": nova_versao}, request=request
    )
    return _serialize_conteudo(cp)
