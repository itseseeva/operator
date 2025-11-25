from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime


# Operator schemas
class OperatorBase(BaseModel):
    name: str
    email: EmailStr
    is_active: bool = True
    max_load: int = 10


class OperatorCreate(OperatorBase):
    pass


class OperatorUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    is_active: Optional[bool] = None
    max_load: Optional[int] = None


class OperatorResponse(OperatorBase):
    id: int

    class Config:
        from_attributes = True


# Source schemas
class SourceBase(BaseModel):
    name: str
    description: Optional[str] = None


class SourceCreate(SourceBase):
    pass


class SourceUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None


class SourceResponse(SourceBase):
    id: int

    class Config:
        from_attributes = True


# SourceOperatorWeight schemas
class SourceOperatorWeightBase(BaseModel):
    operator_id: int
    weight: float = 1.0


class SourceOperatorWeightCreate(SourceOperatorWeightBase):
    pass


class SourceOperatorWeightUpdate(BaseModel):
    weight: Optional[float] = None


class SourceOperatorWeightResponse(BaseModel):
    id: int
    source_id: int
    operator_id: int
    weight: float
    operator: OperatorResponse

    class Config:
        from_attributes = True


# Lead schemas
class LeadBase(BaseModel):
    external_id: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    name: Optional[str] = None


class LeadCreate(LeadBase):
    pass


class LeadResponse(LeadBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# Contact schemas
class ContactBase(BaseModel):
    source_id: int
    message: Optional[str] = None


class ContactCreate(ContactBase):
    # Данные для поиска/создания лида
    external_id: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    name: Optional[str] = None


class ContactResponse(BaseModel):
    id: int
    lead_id: int
    source_id: int
    operator_id: Optional[int] = None
    status: str
    message: Optional[str] = None
    created_at: datetime
    lead: LeadResponse
    source: SourceResponse
    operator: Optional[OperatorResponse] = None

    class Config:
        from_attributes = True


# Statistics schemas
class ContactStatistics(BaseModel):
    operator_id: Optional[int]
    operator_name: Optional[str]
    source_id: int
    source_name: str
    count: int


class LeadWithContacts(LeadResponse):
    contacts: List[ContactResponse] = []

    class Config:
        from_attributes = True

