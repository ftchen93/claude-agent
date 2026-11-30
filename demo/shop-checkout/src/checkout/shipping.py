from decimal import Decimal

from .rates import RATES


def shipping_cost(method: str, region: str) -> Decimal:
    try:
        return RATES[(method, region)]
    except KeyError:
        raise ValueError(f"no rate for {method}/{region}") from None
