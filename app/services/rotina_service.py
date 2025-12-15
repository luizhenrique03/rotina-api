from sqlalchemy.orm import Session
from sqlalchemy import and_, func, or_
from fastapi import HTTPException, status
from datetime import date, datetime
from typing import List, Optional, Tuple
from app.models.orm.rotina import Rotina
from app.models.orm.usuario import Usuario
from app.schemas.rotina import RotinaCreate, RotinaUpdate


def criar_rotina(db: Session, rotina: RotinaCreate, usuario_id: int) -> Rotina:
    """Cria uma nova rotina para o usuário"""
    # Valida que a data não é no passado
    if rotina.data < date.today():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Não é possível criar rotina para datas passadas"
        )
    
    nova_rotina = Rotina(
        nome=rotina.nome,
        descricao=rotina.descricao,
        data=rotina.data,
        horario=rotina.horario,
        usuario_id=usuario_id
    )
    
    db.add(nova_rotina)
    db.commit()
    db.refresh(nova_rotina)
    
    return nova_rotina


def listar_rotinas(
    db: Session,
    usuario_id: int,
    data_filtro: Optional[date] = None,
    concluida: Optional[bool] = None,
    search: Optional[str] = None,
    horario_min: Optional[str] = None,
    horario_max: Optional[str] = None,
    page: int = 1,
    limit: int = 10
) -> Tuple[List[Rotina], int]:
    """Lista rotinas do usuário com filtros opcionais e paginação"""
    from datetime import time as dt_time
    
    # Query base (exclui deletadas)
    query = db.query(Rotina).filter(
        and_(
            Rotina.usuario_id == usuario_id,
            Rotina.deleted_at.is_(None)
        )
    )
    
    # Filtro por data
    if data_filtro:
        query = query.filter(Rotina.data == data_filtro)
    
    # Filtro por status de conclusão
    if concluida is not None:
        query = query.filter(Rotina.concluida == concluida)
    
    # Busca textual (nome ou descrição)
    if search:
        search_pattern = f"%{search}%"
        query = query.filter(
            or_(
                Rotina.nome.ilike(search_pattern),
                Rotina.descricao.ilike(search_pattern)
            )
        )
    
    # Filtro por horário mínimo
    if horario_min:
        try:
            hora, minuto = map(int, horario_min.split(':'))
            time_min = dt_time(hora, minuto)
            query = query.filter(Rotina.horario >= time_min)
        except (ValueError, AttributeError):
            pass
    
    # Filtro por horário máximo
    if horario_max:
        try:
            hora, minuto = map(int, horario_max.split(':'))
            time_max = dt_time(hora, minuto)
            query = query.filter(Rotina.horario <= time_max)
        except (ValueError, AttributeError):
            pass
    
    # Conta total de registros
    total = query.count()
    
    # Aplica paginação
    offset = (page - 1) * limit
    rotinas = query.order_by(Rotina.data, Rotina.horario).offset(offset).limit(limit).all()
    
    return rotinas, total


def obter_rotina(db: Session, rotina_id: int, usuario_id: int) -> Rotina:
    """Obtém uma rotina específica do usuário (não deletada)"""
    rotina = db.query(Rotina).filter(
        and_(
            Rotina.id == rotina_id,
            Rotina.usuario_id == usuario_id,
            Rotina.deleted_at.is_(None)
        )
    ).first()
    
    if not rotina:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Rotina não encontrada"
        )
    
    return rotina


def atualizar_rotina(
    db: Session,
    rotina_id: int,
    rotina_update: RotinaUpdate,
    usuario_id: int
) -> Rotina:
    """Atualiza uma rotina"""
    rotina = obter_rotina(db, rotina_id, usuario_id)
    
    # Valida data se fornecida
    if rotina_update.data and rotina_update.data < date.today():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Não é possível atualizar rotina para data passada"
        )
    
    # Atualiza campos fornecidos
    if rotina_update.nome is not None:
        rotina.nome = rotina_update.nome
    if rotina_update.descricao is not None:
        rotina.descricao = rotina_update.descricao
    if rotina_update.data is not None:
        rotina.data = rotina_update.data
    if rotina_update.horario is not None:
        rotina.horario = rotina_update.horario
    if rotina_update.concluida is not None:
        rotina.concluida = rotina_update.concluida
    
    db.commit()
    db.refresh(rotina)
    
    return rotina


def deletar_rotina(db: Session, rotina_id: int, usuario_id: int) -> None:
    """Deleta uma rotina (soft delete)"""
    rotina = obter_rotina(db, rotina_id, usuario_id)
    rotina.deleted_at = datetime.utcnow()
    db.commit()


def restaurar_rotina(db: Session, rotina_id: int, usuario_id: int) -> Rotina:
    """Restaura uma rotina deletada"""
    rotina = db.query(Rotina).filter(
        and_(
            Rotina.id == rotina_id,
            Rotina.usuario_id == usuario_id,
            Rotina.deleted_at.isnot(None)
        )
    ).first()
    
    if not rotina:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Rotina deletada não encontrada"
        )
    
    rotina.deleted_at = None
    db.commit()
    db.refresh(rotina)
    
    return rotina


def obter_rotinas_do_dia(db: Session, usuario_id: int) -> List[Rotina]:
    """Obtém rotinas do dia atual (sem paginação)"""
    hoje = date.today()
    rotinas, _ = listar_rotinas(db, usuario_id, data_filtro=hoje, page=1, limit=1000)
    return rotinas


