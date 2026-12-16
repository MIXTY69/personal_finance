import pytest
from app.validators import (ValidationError, validate_amount, validate_date,
                            validate_name, validate_type)


def test_amount_ok():
    assert validate_amount("100") == 100.0
    assert validate_amount("10,5") == 10.5


def test_amount_negative():
    with pytest.raises(ValidationError):
        validate_amount("-5")


def test_amount_not_number():
    with pytest.raises(ValidationError):
        validate_amount("abc")


def test_type_variants():
    assert validate_type("1") == "income"
    assert validate_type("расход") == "expense"


def test_type_invalid():
    with pytest.raises(ValidationError):
        validate_type("xxx")


def test_date_ok_and_bad():
    assert validate_date("2026-12-01") == "2026-12-01"
    with pytest.raises(ValidationError):
        validate_date("01.12.2026")


def test_name_empty():
    with pytest.raises(ValidationError):
        validate_name("   ")