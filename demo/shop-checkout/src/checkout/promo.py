from decimal import Decimal, ROUND_HALF_UP

MIN_SPEND = Decimal("20.00")

# code -> (percent off, expired)
CODES = {"SAVE10": (10, False), "SAVE15": (15, False), "OLD2020": (10, True)}


def apply_code(subtotal: Decimal, code: str) -> dict:
    """Validate a promo code and return the discount on the item subtotal (PAY-101)."""
    code = (code or "").strip().upper()
    if code not in CODES:
        return {"error": "Code not recognised", "discount": Decimal("0.00")}
    pct, expired = CODES[code]
    if expired:
        return {"error": "This code has expired", "discount": Decimal("0.00")}
    if subtotal < MIN_SPEND:
        return {"error": "Minimum spend $20", "discount": Decimal("0.00")}
    discount = (subtotal * pct / 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return {"code": code, "discount": discount}
