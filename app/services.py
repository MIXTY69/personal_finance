"""Бизнес-логика: категории, операции, баланс."""
from app.database import Database
from app.models import Category, Transaction
from app.validators import ValidationError


class FinanceService:
    """Сервисный слой приложения."""

    def __init__(self, db: Database):
        self.db = db

    # ---------- Категории ----------
    def add_category(self, name: str, type_: str) -> Category:
        cat = Category(name=name, type=type_)
        try:
            cur = self.db.execute(
                "INSERT INTO categories (name, type) VALUES (?, ?)",
                (cat.name, cat.type),
            )
        except Exception as e:
            raise ValidationError(f"Категория уже существует или ошибка БД: {e}")
        cat.id = cur.lastrowid
        return cat

    def list_categories(self, type_: str | None = None) -> list[Category]:
        if type_:
            rows = self.db.fetchall(
                "SELECT * FROM categories WHERE type = ? ORDER BY name", (type_,)
            )
        else:
            rows = self.db.fetchall("SELECT * FROM categories ORDER BY name")
        return [Category(name=r["name"], type=r["type"], id=r["id"]) for r in rows]

    def delete_category(self, category_id: int) -> None:
        row = self.db.fetchone(
            "SELECT COUNT(*) AS c FROM transactions WHERE category_id = ?",
            (category_id,),
        )
        if row["c"] > 0:
            raise ValidationError("Нельзя удалить категорию, по которой есть операции")
        self.db.execute("DELETE FROM categories WHERE id = ?", (category_id,))

    # ---------- Операции ----------
    def add_transaction(self, amount: float, type_: str, category_id: int,
                        date_: str, comment: str = "") -> Transaction:
        t = Transaction(amount=amount, type=type_, category_id=category_id,
                        date=date_, comment=comment)
        cur = self.db.execute(
            "INSERT INTO transactions (amount, type, category_id, date, comment) "
            "VALUES (?, ?, ?, ?, ?)",
            (t.amount, t.type, t.category_id, t.date, t.comment),
        )
        t.id = cur.lastrowid
        return t

    def update_transaction(self, tx_id: int, **fields) -> Transaction:
        row = self.db.fetchone("SELECT * FROM transactions WHERE id = ?", (tx_id,))
        if not row:
            raise ValidationError("Операция не найдена")
        data = dict(row)
        data.update({k: v for k, v in fields.items() if v is not None})
        t = Transaction(
            amount=data["amount"], type=data["type"],
            category_id=data["category_id"], date=data["date"],
            comment=data["comment"] or "", id=data["id"],
        )
        self.db.execute(
            "UPDATE transactions SET amount=?, type=?, category_id=?, date=?, comment=? "
            "WHERE id=?",
            (t.amount, t.type, t.category_id, t.date, t.comment, t.id),
        )
        return t

    def delete_transaction(self, tx_id: int) -> None:
        self.db.execute("DELETE FROM transactions WHERE id = ?", (tx_id,))

    def list_transactions(self, type_: str | None = None,
                          category_id: int | None = None,
                          date_from: str | None = None,
                          date_to: str | None = None,
                          sort_by: str = "date",
                          descending: bool = True) -> list[Transaction]:
        allowed_sort = {"date", "amount", "id"}
        sort_col = sort_by if sort_by in allowed_sort else "date"
        direction = "DESC" if descending else "ASC"

        sql = ("SELECT t.* FROM transactions t "
               "JOIN categories c ON c.id = t.category_id WHERE 1=1")
        params: list = []
        if type_:
            sql += " AND t.type = ?"
            params.append(type_)
        if category_id:
            sql += " AND t.category_id = ?"
            params.append(category_id)
        if date_from:
            sql += " AND t.date >= ?"
            params.append(date_from)
        if date_to:
            sql += " AND t.date <= ?"
            params.append(date_to)
        sql += f" ORDER BY t.{sort_col} {direction}"

        rows = self.db.fetchall(sql, tuple(params))
        return [Transaction(amount=r["amount"], type=r["type"],
                            category_id=r["category_id"], date=r["date"],
                            comment=r["comment"] or "", id=r["id"]) for r in rows]

    def search_by_comment(self, text: str) -> list[Transaction]:
        rows = self.db.fetchall(
            "SELECT * FROM transactions WHERE comment LIKE ? ORDER BY date DESC",
            (f"%{text}%",),
        )
        return [Transaction(amount=r["amount"], type=r["type"],
                            category_id=r["category_id"], date=r["date"],
                            comment=r["comment"] or "", id=r["id"]) for r in rows]

    # ---------- Аналитика ----------
    def total_income(self) -> float:
        row = self.db.fetchone(
            "SELECT COALESCE(SUM(amount),0) AS s FROM transactions WHERE type='income'"
        )
        return round(row["s"], 2)

    def total_expense(self) -> float:
        row = self.db.fetchone(
            "SELECT COALESCE(SUM(amount),0) AS s FROM transactions WHERE type='expense'"
        )
        return round(row["s"], 2)

    def balance(self) -> float:
        return round(self.total_income() - self.total_expense(), 2)

    def stats_by_category(self) -> list[dict]:
        rows = self.db.fetchall(
            """
            SELECT c.name, t.type, ROUND(SUM(t.amount),2) AS total
            FROM transactions t
            JOIN categories c ON c.id = t.category_id
            GROUP BY c.id, t.type
            ORDER BY total DESC
            """
        )
        return [dict(r) for r in rows]