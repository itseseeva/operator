import random
from typing import Optional, List
from sqlalchemy.orm import Session
from app.models import Operator, SourceOperatorWeight, Contact


def count_active_contacts(operator_id: int, db: Session) -> int:
    """Подсчитывает количество активных обращений у оператора"""
    return db.query(Contact).filter(
        Contact.operator_id == operator_id,
        Contact.status == "active"
    ).count()


def get_available_operators(source_id: int, db: Session) -> List[tuple[Operator, float]]:
    """
    Возвращает список доступных операторов для источника с их весами.
    
    Оператор считается доступным, если:
    1. Он активен (is_active = True)
    2. Его текущая нагрузка (количество активных обращений) меньше лимита (max_load)
    
    Returns:
        List[tuple[Operator, float]]: Список кортежей (оператор, вес)
    """
    # Получаем все связи источника с операторами и их весами
    weights_query = db.query(SourceOperatorWeight).filter(
        SourceOperatorWeight.source_id == source_id
    )
    
    available_operators = []
    
    for weight_record in weights_query:
        operator = weight_record.operator
        
        # Проверяем, что оператор активен
        if not operator.is_active:
            continue
        
        # Проверяем, что оператор не превысил лимит нагрузки
        active_contacts_count = count_active_contacts(operator.id, db)
        if active_contacts_count >= operator.max_load:
            continue
        
        available_operators.append((operator, weight_record.weight))
    
    return available_operators


def select_operator_by_weights(available_operators: List[tuple[Operator, float]]) -> Optional[Operator]:
    """
    Выбирает оператора из списка доступных операторов на основе весов.
    
    Использует вероятностный подход: каждый оператор имеет шанс быть выбранным,
    пропорциональный его весу.
    
    Args:
        available_operators: Список кортежей (оператор, вес)
    
    Returns:
        Optional[Operator]: Выбранный оператор или None, если список пуст
    """
    if not available_operators:
        return None
    
    # Вычисляем сумму всех весов
    total_weight = sum(weight for _, weight in available_operators)
    
    if total_weight <= 0:
        # Если все веса нулевые или отрицательные, выбираем случайного
        return random.choice(available_operators)[0]
    
    # Генерируем случайное число от 0 до total_weight
    random_value = random.uniform(0, total_weight)
    
    # Находим оператора, в диапазон веса которого попало случайное число
    cumulative_weight = 0.0
    for operator, weight in available_operators:
        cumulative_weight += weight
        if random_value <= cumulative_weight:
            return operator
    
    # На случай ошибки округления возвращаем последнего оператора
    return available_operators[-1][0]


def assign_operator_to_contact(source_id: int, db: Session) -> Optional[Operator]:
    """
    Основная функция распределения - выбирает оператора для нового обращения.
    
    Алгоритм:
    1. Получает список доступных операторов для источника (активные, не превысившие лимит)
    2. Выбирает оператора на основе весов (вероятностный подход)
    3. Возвращает выбранного оператора или None, если нет доступных
    
    Args:
        source_id: ID источника (бота)
        db: Сессия базы данных
    
    Returns:
        Optional[Operator]: Выбранный оператор или None
    """
    available_operators = get_available_operators(source_id, db)
    
    if not available_operators:
        return None
    
    return select_operator_by_weights(available_operators)

