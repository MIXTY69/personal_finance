"""Консольный интерфейс."""
from app.services import FinanceService
from app.validators import (ValidationError, validate_amount, validate_date,
                            validate_name, validate_type)


class ConsoleInterface:
    """Меню приложения."""

    def __init__(self, service: FinanceService):
        self.s = service

    def run(self) -> None:
        while True:
            self._print_menu()
            choice = input("Выбор: ").strip()
            try:
                if choice == "0":
                    print("До свидания!")
                    break
                self._handle(choice)
            except ValidationError as e:
                print(f"Ошибка ввода: {e}")
            except Exception as e:
                print(f"Непредвиденная ошибка: {e}")

    def _print_menu(self) -> None:
        print("\n" + "=" * 40)
        print("  МЕНЕДЖЕР ЛИЧНЫХ ФИНАНСОВ")
        print("=" * 40)
        print("1. Добавить категорию")
        print("2. Показать категории")
        print("3. Удалить категорию")
        print("4. Добавить операцию")
        print("5. Показать операции (фильтр/сортировка)")
        print("6. Редактировать операцию")
        print("7. Удалить операцию")
        print("8. Поиск по комментарию")
        print("9. Баланс и статистика")
        print("0. Выход")

    def _handle(self, choice: str) -> None:
        actions = {
            "1": self._add_category, "2": self._show_categories,
            "3": self._delete_category, "4": self._add_transaction,
            "5": self._show_transactions, "6": self._edit_transaction,
            "7": self._delete_transaction, "8": self._search,
            "9": self._stats,
        }
        action = actions.get(choice)
        if not action:
            print("Неизвестная команда")
        else:
            action()

    def _add_category(self) -> None:
        name = validate_name(input("Название категории: "))
        type_ = validate_type(input("Тип (1-доход / 2-расход): "))
        cat = self.s.add_category(name, type_)
        print(f"Создана категория: {cat}")

    def _show_categories(self) -> None:
        cats = self.s.list_categories()
        if not cats:
            print("Категорий пока нет.")
            return
        for c in cats:
            print(c)

    def _delete_category(self) -> None:
        cat_id = int(input("ID категории для удаления: "))
        self.s.delete_category(cat_id)
        print("Удалено")

    def _add_transaction(self) -> None:
        amount = validate_amount(input("Сумма: "))
        type_ = validate_type(input("Тип (1-доход / 2-расход): "))
        cat_id = int(input("ID категории: "))
        date_ = validate_date(input("Дата (YYYY-MM-DD): "))
        comment = input("Комментарий (необязательно): ").strip()
        t = self.s.add_transaction(amount, type_, cat_id, date_, comment)
        print(f"Добавлено: {t}")

    def _show_transactions(self) -> None:
        type_ = input("Фильтр по типу (Enter — все, 1-доход, 2-расход): ").strip()
        type_filter = validate_type(type_) if type_ else None
        sort_by = input("Сортировать по (date/amount/id) [date]: ").strip() or "date"
        desc = input("По убыванию? (y/n) [y]: ").strip().lower() != "n"
        rows = self.s.list_transactions(type_=type_filter, sort_by=sort_by, descending=desc)
        if not rows:
            print("Операций не найдено")
            return
        for r in rows:
            print(r)

    def _edit_transaction(self) -> None:
        tx_id = int(input("ID операции: "))
        amount = input("Новая сумма (Enter — не менять): ").strip()
        comment = input("Новый комментарий (Enter — не менять): ").strip()
        fields = {}
        if amount:
            fields["amount"] = validate_amount(amount)
        if comment:
            fields["comment"] = comment
        t = self.s.update_transaction(tx_id, **fields)
        print(f"Обновлено: {t}")

    def _delete_transaction(self) -> None:
        tx_id = int(input("ID операции: "))
        self.s.delete_transaction(tx_id)
        print("Удалено")

    def _search(self) -> None:
        text = input("Текст для поиска: ").strip()
        for t in self.s.search_by_comment(text):
            print(t)

    def _stats(self) -> None:
        print(f"Доходы:  {self.s.total_income():.2f}")
        print(f"Расходы: {self.s.total_expense():.2f}")
        print(f"Баланс:  {self.s.balance():.2f}")
        stats = self.s.stats_by_category()
        if stats:
            print("\nПо категориям:")
            for row in stats:
                print(f"  {row['name']} ({row['type']}): {row['total']}")