from __future__ import annotations
from typing import List, Tuple, Protocol
from models import HotDog
from inventory import Inventory

class DiscountStrategy(Protocol):
    def discount_coef(self, qty: int) -> float: ...

class TieredDiscount:
    """Strategy: ступенчатая скидка по количеству."""
    def __init__(self, tiers: List[Tuple[int, float]]):
        self._tiers = sorted(tiers, key=lambda t: t[0])

    def discount_coef(self, qty: int) -> float:
        disc = 0.0
        for q_min, d in self._tiers:
            if qty >= q_min: disc = d
            else: break
        return 1.0 - disc

class PricingService:
    """SRP: расчёт цены/себестоимости; DIP: зависит от абстрактной стратегии скидки."""
    def __init__(self, inventory: Inventory, discount: DiscountStrategy):
        self.inventory = inventory
        self.discount = discount

    def price_hotdog(self, hotdog: HotDog, qty: int):
        """Возвращает (revenue, cost, discount_applied)."""
        # агрегируем без списания
        cost_unit = sell_unit = 0.0
        for n, q in hotdog.components.items():
            it = self.inventory._items[n]
            cost_unit += it.spec.cost_price * q
            sell_unit += it.spec.sell_price * q
        coef = self.discount.discount_coef(qty)
        revenue = sell_unit * qty * coef * hotdog.base_markup
        cost = cost_unit * qty
        return revenue, cost, (1 - coef)
