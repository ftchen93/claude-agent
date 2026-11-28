from decimal import Decimal

import pytest

from checkout.cart import Cart


def test_add_merges_same_sku():
    c = Cart()
    c.add("A", "5.00")
    c.add("A", "5.00", 2)
    assert c.lines[0].qty == 3
    assert c.subtotal() == Decimal("15.00")


def test_remove_drops_line_at_zero():
    c = Cart()
    c.add("A", "5.00", 2)
    c.remove("A", 2)
    assert c.lines == []


def test_add_rejects_zero_qty():
    with pytest.raises(ValueError):
        Cart().add("A", "5.00", 0)
