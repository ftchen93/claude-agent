from decimal import Decimal

from checkout.promo import apply_code


def test_TC_001_applies_save10_on_20():
    assert apply_code(Decimal("20.00"), "SAVE10")["discount"] == Decimal("2.00")


def test_TC_002_rounds_half_up():
    assert apply_code(Decimal("20.05"), "SAVE10")["discount"] == Decimal("2.01")


def test_TC_003_rejects_expired():
    assert apply_code(Decimal("25.00"), "OLD2020")["error"] == "This code has expired"


def test_TC_004_rejects_unknown():
    assert apply_code(Decimal("25.00"), "NOPE")["error"] == "Code not recognised"


def test_TC_005_minimum_spend():
    r = apply_code(Decimal("19.99"), "SAVE10")
    assert r["error"] == "Minimum spend $20"
    assert r["discount"] == Decimal("0.00")
