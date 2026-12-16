import pytest
from app.database import Database
from app.services import FinanceService
from app.validators import ValidationError


@pytest.fixture
def service(tmp_path):
    db = Database(tmp_path / "test.db")
    yield FinanceService(db)
    db.close()


def test_add_and_list_category(service):
    c = service.add_category("Продукты", "expense")
    assert c.id is not None
    cats = service.list_categories("expense")
    assert any(x.name == "Продукты" for x in cats)


def test_duplicate_category(service):
    service.add_category("Зарплата", "income")
    with pytest.raises(ValidationError):
        service.add_category("Зарплата", "income")


def test_add_transaction_and_balance(service):
    income = service.add_category("Зарплата", "income")
    expense = service.add_category("Кафе", "expense")
    service.add_transaction(50000, "income", income.id, "2026-12-01", "ЗП")
    service.add_transaction(1500.5, "expense", expense.id, "2026-12-02", "Обед")
    assert service.total_income() == 50000
    assert service.total_expense() == 1500.5
    assert service.balance() == 48499.5


def test_filter_and_sort(service):
    c1 = service.add_category("ЗП", "income")
    c2 = service.add_category("Еда", "expense")
    service.add_transaction(1000, "expense", c2.id, "2026-12-01")
    service.add_transaction(200, "expense", c2.id, "2026-12-03")
    service.add_transaction(5000, "income", c1.id, "2026-12-02")

    expenses = service.list_transactions(type_="expense", sort_by="amount", descending=True)
    assert [t.amount for t in expenses] == [1000, 200]

    filtered = service.list_transactions(date_from="2026-12-02", date_to="2026-12-03")
    assert len(filtered) == 2


def test_update_and_delete_transaction(service):
    c = service.add_category("Развлечения", "expense")
    t = service.add_transaction(100, "expense", c.id, "2026-12-01", "Кино")
    updated = service.update_transaction(t.id, amount=200, comment="Кино+попкорн")
    assert updated.amount == 200
    assert updated.comment == "Кино+попкорн"

    service.delete_transaction(t.id)
    assert service.list_transactions() == []


def test_cannot_delete_used_category(service):
    c = service.add_category("Транспорт", "expense")
    service.add_transaction(50, "expense", c.id, "2026-12-01")
    with pytest.raises(ValidationError):
        service.delete_category(c.id)


def test_search_by_comment(service):
    c = service.add_category("Еда", "expense")
    service.add_transaction(300, "expense", c.id, "2026-12-01", "бизнес-ланч")
    service.add_transaction(500, "expense", c.id, "2026-12-02", "ужин с друзьями")
    found = service.search_by_comment("ланч")
    assert len(found) == 1
    assert found[0].amount == 300