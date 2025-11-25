from datetime import datetime


from typing import Any


from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Operator(Base):
    """Оператор - сотрудник, который обрабатывает обращения лидов"""
    __tablename__ = "operators"

    id = Column[int](Integer, primary_key=True, index=True)
    name = Column[str](String, nullable=False, index=True)
    email = Column[str](String, unique=True, index=True)
    is_active = Column[bool](Boolean, default=True, nullable=False)
    max_load = Column[int](Integer, default=10, nullable=False)  # Максимальное количество активных обращений

    # Связи
    source_weights = relationship("SourceOperatorWeight", back_populates="operator", cascade="all, delete-orphan")
    contacts = relationship("Contact", back_populates="operator")


class Source(Base):
    """Источник (бот) - канал, из которого приходит обращение"""
    __tablename__ = "sources"

    id = Column[int](Integer, primary_key=True, index=True)
    name = Column[str](String, nullable=False, unique=True, index=True)
    description = Column[str](String, nullable=True)

    # Связи
    operator_weights = relationship("SourceOperatorWeight", back_populates="source", cascade="all, delete-orphan")
    contacts = relationship("Contact", back_populates="source")


class SourceOperatorWeight(Base):
    """Таблица связи источников и операторов с весами (компетенциями)"""
    __tablename__ = "source_operator_weights"

    id = Column[int](Integer, primary_key=True, index=True)
    source_id = Column[int](Integer, ForeignKey("sources.id"), nullable=False)
    operator_id = Column[int](Integer, ForeignKey("operators.id"), nullable=False)
    weight = Column[Any](Float, nullable=False, default=1.0)  # Вес для распределения трафика

    # Связи
    source = relationship("Source", back_populates="operator_weights")
    operator = relationship("Operator", back_populates="source_weights")

    # Уникальная комбинация источника и оператора
    __table_args__ = (
        {"sqlite_autoincrement": True},
    )


class Lead(Base):
    """Лид - конечный клиент, который может обращаться через разные источники"""
    __tablename__ = "leads"

    id = Column[int](Integer, primary_key=True, index=True)
    external_id = Column[str](String, unique=True, index=True, nullable=True)  # Внешний идентификатор (например, из внешней системы)
    phone = Column[str](String, index=True, nullable=True)  # Телефон для идентификации
    email = Column[str](String, index=True, nullable=True)  # Email для идентификации
    name = Column[str](String, nullable=True)
    created_at = Column[datetime](DateTime(timezone=True), server_default=func.now())
    updated_at = Column[datetime](DateTime(timezone=True), onupdate=func.now())

    # Связи
    contacts = relationship("Contact", back_populates="lead")


class Contact(Base):
    """Обращение/контакт - конкретный факт обращения лида из источника"""
    __tablename__ = "contacts"

    id = Column[int](Integer, primary_key=True, index=True)
    lead_id = Column[int](Integer, ForeignKey("leads.id"), nullable=False)
    source_id = Column[int](Integer, ForeignKey("sources.id"), nullable=False)
    operator_id = Column[int](Integer, ForeignKey("operators.id"), nullable=True)  # Может быть None, если нет доступных операторов
    status = Column[str](String, default="active", nullable=False)  # active, closed, cancelled
    message = Column[str](String, nullable=True)  # Сообщение от лида
    created_at = Column[datetime](DateTime(timezone=True), server_default=func.now())

    # Связи
    lead = relationship("Lead", back_populates="contacts")
    source = relationship("Source", back_populates="contacts")
    operator = relationship("Operator", back_populates="contacts")

