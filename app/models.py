"""Модели данных: Category и Transaction."""
from dataclasses import dataclass
from datetime import date


@dataclass
class Category:
    """Категория дохода или расхода."""
    name: str
    type: str
    id: int | None = None

    def __post_init__(self):
        if self.type not in ("income", "expense"):
            raise ValueError("Тип категории должен быть 'income' или 'expense'")
        if not self.name.strip():
            raise ValueError("Название категории не может быть пустым")

    def __str__(self) -> str:
        kind = "Доход" if self.type == "income" else "Расход"
        return f"[{self.id}] {self.name} ({kind})"


@dataclass
class Transaction:
    """Финансовая операция (доход или расход)."""
    amount: float
    type: str
    category_id: int
    date: str
    comment: str = ""
    id: int | None = None

    def __post_init__(self):
        if self.type not in ("income", "expense"):
            raise ValueError("Тип операции должен быть 'income' или 'expense'")
        if self.amount <= 0:
            raise ValueError("Сумма должна быть положительной")
        if not _is_iso_date(self.date):
            raise ValueError("Дата должна быть в формате YYYY-MM-DD")

    def signed_amount(self) -> float:
        return self.amount if self.type == "income" else -self.amount

    def __str__(self) -> str:
        sign = "+" if self.type == "income" else "-"
        return (f"[{self.id}] {self.date} {sign}{self.amount:.2f} "
                f"(категория {self.category_id}) {self.comment}")


def _is_iso_date(value: str) -> bool:
    try:
        date.fromisoformat(value)
        return True
    except (ValueError, TypeError):
        return False