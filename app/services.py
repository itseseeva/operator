from typing import Optional
from sqlalchemy.orm import Session
from app.models import Lead
from app.schemas import LeadCreate


def find_or_create_lead(
    external_id: Optional[str] = None,
    phone: Optional[str] = None,
    email: Optional[str] = None,
    name: Optional[str] = None,
    db: Session = None
) -> Lead:
    """
    Находит существующего лида или создает нового.
    
    Алгоритм поиска (по приоритету):
    1. По external_id (если указан)
    2. По phone (если указан)
    3. По email (если указан)
    
    Если лид не найден по всем критериям, создается новый.
    
    Args:
        external_id: Внешний идентификатор лида
        phone: Телефон лида
        email: Email лида
        name: Имя лида
        db: Сессия базы данных
    
    Returns:
        Lead: Найденный или созданный лид
    """
    # Поиск по external_id (высший приоритет)
    if external_id:
        lead = db.query(Lead).filter(Lead.external_id == external_id).first()
        if lead:
            # Обновляем данные, если они изменились
            if phone and lead.phone != phone:
                lead.phone = phone
            if email and lead.email != email:
                lead.email = email
            if name and lead.name != name:
                lead.name = name
            db.commit()
            db.refresh(lead)
            return lead
    
    # Поиск по телефону
    if phone:
        lead = db.query(Lead).filter(Lead.phone == phone).first()
        if lead:
            # Обновляем external_id и другие данные, если нужно
            if external_id and not lead.external_id:
                lead.external_id = external_id
            if email and lead.email != email:
                lead.email = email
            if name and lead.name != name:
                lead.name = name
            db.commit()
            db.refresh(lead)
            return lead
    
    # Поиск по email
    if email:
        lead = db.query(Lead).filter(Lead.email == email).first()
        if lead:
            # Обновляем external_id и другие данные, если нужно
            if external_id and not lead.external_id:
                lead.external_id = external_id
            if phone and lead.phone != phone:
                lead.phone = phone
            if name and lead.name != name:
                lead.name = name
            db.commit()
            db.refresh(lead)
            return lead
    
    # Лид не найден - создаем нового
    new_lead = Lead(
        external_id=external_id,
        phone=phone,
        email=email,
        name=name
    )
    db.add(new_lead)
    db.commit()
    db.refresh(new_lead)
    return new_lead

