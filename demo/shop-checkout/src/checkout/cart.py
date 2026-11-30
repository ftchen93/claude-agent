from dataclasses import dataclass, field
from decimal import Decimal


@dataclass
class Line:
    sku: str
    unit_price: Decimal
    qty: int


@dataclass
class Cart:
    lines: list = field(default_factory=list)

    def add(self, sku: str, unit_price: str, qty: int = 1) -> None:
        if qty < 1:
            raise ValueError("qty must be at least 1")
        for line in self.lines:
            if line.sku == sku:
                line.qty += qty
                return
        self.lines.append(Line(sku, Decimal(unit_price), qty))

    def remove(self, sku: str, qty: int = 1) -> None:
        for line in self.lines:
            if line.sku == sku:
                line.qty -= qty
                if line.qty <= 0:
                    self.lines.remove(line)
                return
        raise KeyError(sku)

    def subtotal(self) -> Decimal:
        return sum((l.unit_price * l.qty for l in self.lines), Decimal("0.00"))
