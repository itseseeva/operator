from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, case
from typing import List, Dict, Any
from app.database import get_db
from app.models import Contact, Operator, Source

router = APIRouter()


@router.get("/distribution")
def get_distribution_statistics(db: Session = Depends(get_db)):
    """
    Получить статистику распределения обращений по операторам и источникам.
    
    Возвращает:
    - Общее количество обращений по каждому оператору и источнику
    - Количество активных обращений
    """
    # Статистика по операторам и источникам
    stats = db.query(
        Contact.operator_id,
        Contact.source_id,
        func.count(Contact.id).label('total_count'),
        func.sum(case((Contact.status == 'active', 1), else_=0)).label('active_count')
    ).group_by(Contact.operator_id, Contact.source_id).all()
    
    result = []
    for stat in stats:
        operator = db.query(Operator).filter(Operator.id == stat.operator_id).first() if stat.operator_id else None
        source = db.query(Source).filter(Source.id == stat.source_id).first()
        
        result.append({
            "operator_id": stat.operator_id,
            "operator_name": operator.name if operator else None,
            "source_id": stat.source_id,
            "source_name": source.name if source else None,
            "total_contacts": stat.total_count,
            "active_contacts": stat.active_count or 0
        })
    
    return {"distribution": result}


@router.get("/operators/{operator_id}/load")
def get_operator_load(operator_id: int, db: Session = Depends(get_db)):
    """
    Получить информацию о текущей нагрузке оператора.
    Возвращает текущее количество активных обращений и лимит.
    """
    operator = db.query(Operator).filter(Operator.id == operator_id).first()
    if not operator:
        return {"error": "Operator not found"}
    
    active_count = db.query(Contact).filter(
        Contact.operator_id == operator_id,
        Contact.status == 'active'
    ).count()
    
    return {
        "operator_id": operator_id,
        "operator_name": operator.name,
        "current_load": active_count,
        "max_load": operator.max_load,
        "available_capacity": max(0, operator.max_load - active_count),
        "is_overloaded": active_count >= operator.max_load
    }

