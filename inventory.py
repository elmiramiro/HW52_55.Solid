from __future__ import annotations
from typing import Dict, List, Protocol, Tuple
from models import IngredientSpec, StockItem

class InventoryObserver(Protocol):
    def on_low_stock(self, name: str, qty: float, threshold: float) -> None: ...

class Inventory:
    """SRP: управление остатками; Observer: оповещения о низких остатках."""
    def __init__(self, items: Dict[str, StockItem]):
        self._items = items
        self._observers: List[InventoryObserver] = []

    def subscribe(self, obs: InventoryObserver):
        self._observers.append(obs)

    def _notify_low(self, name: str):
        it = self._items[name]
        if it.qty <= it.spec.low_stock_threshold:
            for obs in self._observers:
                obs.on_low_stock(name, it.qty, it.spec.low_stock_threshold)

    def has(self, req: Dict[str, float]) -> bool:
        return all(self._items.get(n) and self._items[n].qty >= q for n, q in req.items())

    def reserve_and_consume(self, req: Dict[str, float]) -> Tuple[float, float]:
        """Списывает; возвращает (total_cost, total_sell_components)."""
        missing = {n: q - (self._items.get(n).qty if self._items.get(n) else 0)
                   for n, q in req.items() if not self._items.get(n) or self._items[n].qty < q}
        if missing:
            raise ValueError(f"Недостаточно компонентов: {missing}")
        total_cost = 0.0
        total_sell = 0.0
        for n, q in req.items():
            it = self._items[n]
            it.qty -= q
            total_cost += it.spec.cost_price * q
            total_sell += it.spec.sell_price * q
            self._notify_low(n)
        return total_cost, total_sell

    def snapshot(self):
        return list(self._items.values())

# Консольный наблюдатель
class ConsoleLowStockNotifier:
    def on_low_stock(self, name: str, qty: float, threshold: float) -> None:
        print(f"[СКЛАД] '{name}' заканчивается: {qty:.1f} (порог {threshold:.1f}). Закупите пополнение.")
