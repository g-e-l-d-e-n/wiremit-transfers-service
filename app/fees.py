from decimal import Decimal, ROUND_HALF_UP

FEE_RATE = Decimal("0.03")
MIN_FEE = Decimal("2.00")
CENT = Decimal("0.01")


def calculate_fee(amount) -> Decimal:
    amount = Decimal(str(amount))
    fee = (amount * FEE_RATE).quantize(CENT, rounding=ROUND_HALF_UP)
    return max(fee, MIN_FEE)