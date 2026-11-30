from decimal import Decimal

import pytest

from checkout.cart import Cart
from checkout.shipping import shipping_cost
from checkout.totals import order_total


def test_standard_domestic_rate():
    assert shipping_cost("standard", "domestic") == Decimal("4.99")


def test_unknown_rate_raises():
    with pytest.raises(ValueError):
        shipping_cost("drone", "domestic")


def test_total_with_promo_and_shipping():
    c = Cart()
    c.add("A", "25.00")
    t = order_total(c, code="SAVE10")
    assert t["discount"] == Decimal("2.50")
    assert t["total"] == Decimal("27.49")
