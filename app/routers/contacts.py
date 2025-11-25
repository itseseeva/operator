from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import Contact, Source
from app.schemas import ContactCreate, ContactResponse
from app.services import find_or_create_lead
from app.distribution import assign_operator_to_contact

router = APIRouter()


@router.post("/", response_model=ContactResponse, status_code=201)
def create_contact(contact: ContactCreate, db: Session = Depends(get_db)):
    """
    Регистрация нового обращения от лида.
    
    Алгоритм:
    1. Находит или создает лида по предоставленным данным (external_id, phone, email)
    2. Проверяет существование источника
    3. Выбирает оператора по алгоритму распределения (веса, лимиты)
    4. Создает обращение и связывает его с лидом, источником и оператором
    
    Если подходящих операторов нет, обращение создается без оператора (operator_id = None).
    """
    # Проверяем, что источник существует
    source = db.query(Source).filter(Source.id == contact.source_id).first()
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")
    
    # Находим или создаем лида
    lead = find_or_create_lead(
        external_id=contact.external_id,
        phone=contact.phone,
        email=contact.email,
        name=contact.name,
        db=db
    )
    
    # Выбираем оператора для этого обращения
    operator = assign_operator_to_contact(contact.source_id, db)
    
    # Создаем обращение
    new_contact = Contact(
        lead_id=lead.id,
        source_id=contact.source_id,
        operator_id=operator.id if operator else None,
        message=contact.message,
        status="active"
    )
    db.add(new_contact)
    db.commit()
    db.refresh(new_contact)
    
    # Загружаем связанные объекты для ответа
    db.refresh(new_contact.lead)
    db.refresh(new_contact.source)
    if new_contact.operator:
        db.refresh(new_contact.operator)
    
    return new_contact


@router.get("/", response_model=List[ContactResponse])
def list_contacts(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Получить список всех обращений"""
    contacts = db.query(Contact).offset(skip).limit(limit).all()
    return contacts


@router.get("/{contact_id}", response_model=ContactResponse)
def get_contact(contact_id: int, db: Session = Depends(get_db)):
    """Получить информацию об обращении по ID"""
    contact = db.query(Contact).filter(Contact.id == contact_id).first()
    if not contact:
        raise HTTPException(status_code=404, detail="Contact not found")
    return contact


@router.patch("/{contact_id}/status", response_model=ContactResponse)
def update_contact_status(
    contact_id: int,
    status: str,
    db: Session = Depends(get_db)
):
    """Обновить статус обращения (например, закрыть обращение). Статус передается как query параметр."""
    contact = db.query(Contact).filter(Contact.id == contact_id).first()
    if not contact:
        raise HTTPException(status_code=404, detail="Contact not found")
    
    allowed_statuses = ["active", "closed", "cancelled"]
    if status not in allowed_statuses:
        raise HTTPException(status_code=400, detail=f"Status must be one of: {', '.join(allowed_statuses)}")
    
    contact.status = status
    db.commit()
    db.refresh(contact)
    return contact

