from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import Source, SourceOperatorWeight, Operator
from app.schemas import (
    SourceCreate, SourceUpdate, SourceResponse,
    SourceOperatorWeightCreate, SourceOperatorWeightUpdate, SourceOperatorWeightResponse
)

router = APIRouter()


@router.post("/", response_model=SourceResponse, status_code=201)
def create_source(source: SourceCreate, db: Session = Depends(get_db)):
    """Создание нового источника (бота)"""
    db_source = db.query(Source).filter(Source.name == source.name).first()
    if db_source:
        raise HTTPException(status_code=400, detail="Source with this name already exists")
    
    db_source = Source(**source.model_dump())
    db.add(db_source)
    db.commit()
    db.refresh(db_source)
    return db_source


@router.get("/", response_model=List[SourceResponse])
def list_sources(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Получить список всех источников"""
    sources = db.query(Source).offset(skip).limit(limit).all()
    return sources


@router.get("/{source_id}", response_model=SourceResponse)
def get_source(source_id: int, db: Session = Depends(get_db)):
    """Получить информацию об источнике по ID"""
    source = db.query(Source).filter(Source.id == source_id).first()
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")
    return source


@router.patch("/{source_id}", response_model=SourceResponse)
def update_source(
    source_id: int,
    source_update: SourceUpdate,
    db: Session = Depends(get_db)
):
    """Обновить информацию об источнике"""
    source = db.query(Source).filter(Source.id == source_id).first()
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")
    
    update_data = source_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(source, field, value)
    
    db.commit()
    db.refresh(source)
    return source


@router.delete("/{source_id}", status_code=204)
def delete_source(source_id: int, db: Session = Depends(get_db)):
    """Удалить источник"""
    source = db.query(Source).filter(Source.id == source_id).first()
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")
    
    db.delete(source)
    db.commit()
    return None


# Endpoints for managing operator weights for sources
@router.post("/{source_id}/operators", response_model=SourceOperatorWeightResponse, status_code=201)
def add_operator_to_source(
    source_id: int,
    weight_data: SourceOperatorWeightCreate,
    db: Session = Depends(get_db)
):
    """Добавить оператора к источнику с указанием веса (компетенции)"""
    source = db.query(Source).filter(Source.id == source_id).first()
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")
    
    operator = db.query(Operator).filter(Operator.id == weight_data.operator_id).first()
    if not operator:
        raise HTTPException(status_code=404, detail="Operator not found")
    
    # Проверяем, не существует ли уже такая связь
    existing = db.query(SourceOperatorWeight).filter(
        SourceOperatorWeight.source_id == source_id,
        SourceOperatorWeight.operator_id == weight_data.operator_id
    ).first()
    
    if existing:
        raise HTTPException(status_code=400, detail="Operator already assigned to this source")
    
    weight_record = SourceOperatorWeight(
        source_id=source_id,
        operator_id=weight_data.operator_id,
        weight=weight_data.weight
    )
    db.add(weight_record)
    db.commit()
    db.refresh(weight_record)
    return weight_record


@router.get("/{source_id}/operators", response_model=List[SourceOperatorWeightResponse])
def get_source_operators(source_id: int, db: Session = Depends(get_db)):
    """Получить список операторов и их весов для источника"""
    source = db.query(Source).filter(Source.id == source_id).first()
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")
    
    weights = db.query(SourceOperatorWeight).filter(
        SourceOperatorWeight.source_id == source_id
    ).all()
    return weights


@router.patch("/{source_id}/operators/{operator_id}", response_model=SourceOperatorWeightResponse)
def update_operator_weight(
    source_id: int,
    operator_id: int,
    weight_update: SourceOperatorWeightUpdate,
    db: Session = Depends(get_db)
):
    """Обновить вес оператора для источника"""
    weight_record = db.query(SourceOperatorWeight).filter(
        SourceOperatorWeight.source_id == source_id,
        SourceOperatorWeight.operator_id == operator_id
    ).first()
    
    if not weight_record:
        raise HTTPException(status_code=404, detail="Operator weight not found")
    
    if weight_update.weight is not None:
        weight_record.weight = weight_update.weight
    
    db.commit()
    db.refresh(weight_record)
    return weight_record


@router.delete("/{source_id}/operators/{operator_id}", status_code=204)
def remove_operator_from_source(
    source_id: int,
    operator_id: int,
    db: Session = Depends(get_db)
):
    """Удалить оператора из источника"""
    weight_record = db.query(SourceOperatorWeight).filter(
        SourceOperatorWeight.source_id == source_id,
        SourceOperatorWeight.operator_id == operator_id
    ).first()
    
    if not weight_record:
        raise HTTPException(status_code=404, detail="Operator weight not found")
    
    db.delete(weight_record)
    db.commit()
    return None

