from decimal import Decimal

from .cart import Cart
from .promo import apply_code
from .shipping import shipping_cost


def order_total(cart: Cart, method: str = "standard", region: str = "domestic", code: str = "") -> dict:
    subtotal = cart.subtotal()
    promo = apply_code(subtotal, code) if code else {"discount": Decimal("0.00")}
    shipping = shipping_cost(method, region)
    total = subtotal - promo["discount"] + shipping
    result = {"subtotal": subtotal, "discount": promo["discount"], "shipping": shipping, "total": total}
    if "error" in promo:
        result["promo_error"] = promo["error"]
    return result
