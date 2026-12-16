"""Точка входа."""
from app.database import Database
from app.interface import ConsoleInterface
from app.services import FinanceService


def main() -> None:
    db = Database()
    service = FinanceService(db)
    try:
        ConsoleInterface(service).run()
    finally:
        db.close()


if __name__ == "__main__":
    main()