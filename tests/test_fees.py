from decimal import Decimal

import pytest

from app.fees import calculate_fee


@pytest.mark.parametrize("amount, expected", [
    ("10.00", "2.00"),
    ("50.00", "2.00"),
    ("66.67", "2.00"),
    ("100.00", "3.00"),
    ("1000.00", "30.00"),
])
def test_expected_fees(amount, expected):
    assert calculate_fee(Decimal(amount)) == Decimal(expected)


def test_fee_above_minimum_keeps_cents():
    assert calculate_fee(Decimal("123.45")) == Decimal("3.70")


def test_minimum_fee_applies_below_threshold():
    assert calculate_fee(Decimal("66.66")) == Decimal("2.00")


def test_accepts_float_input():
    assert calculate_fee(100.0) == Decimal("3.00")