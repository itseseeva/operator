from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import Lead
from app.schemas import LeadResponse, LeadWithContacts

router = APIRouter()


@router.get("/", response_model=List[LeadResponse])
def list_leads(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Получить список всех лидов"""
    leads = db.query(Lead).offset(skip).limit(limit).all()
    return leads


@router.get("/{lead_id}", response_model=LeadWithContacts)
def get_lead(lead_id: int, db: Session = Depends(get_db)):
    """Получить информацию о лиде со всеми его обращениями"""
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    return lead


@router.get("/{lead_id}/contacts", response_model=LeadWithContacts)
def get_lead_contacts(lead_id: int, db: Session = Depends(get_db)):
    """Получить все обращения конкретного лида"""
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    return lead

