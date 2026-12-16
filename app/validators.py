"""Валидаторы пользовательского ввода."""
from datetime import date


class ValidationError(Exception):
    """Ошибка валидации данных."""


def validate_amount(value: str) -> float:
    try:
        amount = float(value.replace(",", "."))
    except (ValueError, AttributeError):
        raise ValidationError("Сумма должна быть числом")
    if amount <= 0:
        raise ValidationError("Сумма должна быть больше нуля")
    if amount > 1_000_000_000:
        raise ValidationError("Слишком большая сумма")
    return round(amount, 2)


def validate_type(value: str) -> str:
    value = value.strip().lower()
    if value in ("income", "доход", "1"):
        return "income"
    if value in ("expense", "расход", "2"):
        return "expense"
    raise ValidationError("Тип должен быть 'income'/'expense' (или 1/2)")


def validate_date(value: str) -> str:
    value = value.strip()
    try:
        d = date.fromisoformat(value)
    except ValueError:
        raise ValidationError("Дата должна быть в формате YYYY-MM-DD")
    if d.year < 2000 or d.year > 2100:
        raise ValidationError("Год вне допустимого диапазона")
    return value


def validate_name(value: str) -> str:
    value = value.strip()
    if not value:
        raise ValidationError("Название не может быть пустым")
    if len(value) > 50:
        raise ValidationError("Название слишком длинное (max 50)")
    return value