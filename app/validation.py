from decimal import Decimal

MIN_AMOUNT = Decimal("10")
MAX_AMOUNT = Decimal("1000")
CENT = Decimal("0.01")


class ValidationError(Exception):
    pass


def parse_transfer_request(data):
    if not isinstance(data, dict):
        raise ValidationError("request body must be a JSON object")

    errors = []

    ids = {}
    for name in ("customerId", "recipientId"):
        value = data.get(name)
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            errors.append(f"{name} must be a positive integer")
        else:
            ids[name] = value

    amount = None
    raw = data.get("amount")
    if raw is None or isinstance(raw, bool):
        errors.append("amount is required and must be a number")
    else:
        try:
            candidate = Decimal(str(raw))
        except Exception:
            errors.append("amount must be a number")
        else:
            if not candidate.is_finite():
                errors.append("amount must be a number")
            elif not MIN_AMOUNT <= candidate <= MAX_AMOUNT:
                errors.append("amount must be between 10 and 1000")
            elif candidate != candidate.quantize(CENT):
                errors.append("amount must have at most 2 decimal places")
            else:
                amount = candidate

    if errors:
        raise ValidationError("; ".join(errors))

    return ids["customerId"], ids["recipientId"], amount