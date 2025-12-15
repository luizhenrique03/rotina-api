"""
Serviço para estatísticas de rotinas
"""
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from datetime import date, timedelta
from app.models.orm.rotina import Rotina


def obter_estatisticas_gerais(db: Session, usuario_id: int) -> dict:
    """Obtém estatísticas gerais das rotinas do usuário"""
    query = db.query(Rotina).filter(
        and_(
            Rotina.usuario_id == usuario_id,
            Rotina.deleted_at.is_(None)
        )
    )
    
    total = query.count()
    concluidas = query.filter(Rotina.concluida == True).count()
    pendentes = total - concluidas
    
    return {
        "total": total,
        "concluidas": concluidas,
        "pendentes": pendentes,
        "percentual_concluido": round((concluidas / total * 100) if total > 0 else 0, 2)
    }


def obter_estatisticas_semana(db: Session, usuario_id: int) -> dict:
    """Obtém estatísticas da semana atual"""
    hoje = date.today()
    inicio_semana = hoje - timedelta(days=hoje.weekday())
    fim_semana = inicio_semana + timedelta(days=6)
    
    query = db.query(Rotina).filter(
        and_(
            Rotina.usuario_id == usuario_id,
            Rotina.data >= inicio_semana,
            Rotina.data <= fim_semana,
            Rotina.deleted_at.is_(None)
        )
    )
    
    total = query.count()
    concluidas = query.filter(Rotina.concluida == True).count()
    pendentes = total - concluidas
    
    # Estatísticas por dia
    rotinas_por_dia = {}
    for i in range(7):
        dia = inicio_semana + timedelta(days=i)
        rotinas_dia = query.filter(Rotina.data == dia).count()
        concluidas_dia = query.filter(
            and_(Rotina.data == dia, Rotina.concluida == True)
        ).count()
        rotinas_por_dia[dia.isoformat()] = {
            "total": rotinas_dia,
            "concluidas": concluidas_dia,
            "pendentes": rotinas_dia - concluidas_dia
        }
    
    return {
        "periodo": {
            "inicio": inicio_semana.isoformat(),
            "fim": fim_semana.isoformat()
        },
        "total": total,
        "concluidas": concluidas,
        "pendentes": pendentes,
        "percentual_concluido": round((concluidas / total * 100) if total > 0 else 0, 2),
        "por_dia": rotinas_por_dia
    }


def obter_estatisticas_mes(db: Session, usuario_id: int) -> dict:
    """Obtém estatísticas do mês atual"""
    hoje = date.today()
    inicio_mes = date(hoje.year, hoje.month, 1)
    
    # Último dia do mês
    if hoje.month == 12:
        fim_mes = date(hoje.year + 1, 1, 1) - timedelta(days=1)
    else:
        fim_mes = date(hoje.year, hoje.month + 1, 1) - timedelta(days=1)
    
    query = db.query(Rotina).filter(
        and_(
            Rotina.usuario_id == usuario_id,
            Rotina.data >= inicio_mes,
            Rotina.data <= fim_mes,
            Rotina.deleted_at.is_(None)
        )
    )
    
    total = query.count()
    concluidas = query.filter(Rotina.concluida == True).count()
    pendentes = total - concluidas
    
    return {
        "periodo": {
            "inicio": inicio_mes.isoformat(),
            "fim": fim_mes.isoformat()
        },
        "total": total,
        "concluidas": concluidas,
        "pendentes": pendentes,
        "percentual_concluido": round((concluidas / total * 100) if total > 0 else 0, 2)
    }

