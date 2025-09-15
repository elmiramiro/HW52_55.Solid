from __future__ import annotations
from dataclasses import dataclass, field, asdict
from typing import Dict, List

class ValidationError(Exception):
    pass

# Ингредиенты/цены
@dataclass(frozen=True)
class IngredientSpec:
    name: str
    unit: str              # 'шт' / 'г' / 'порц'
    cost_price: float      # закуп за unit
    sell_price: float      # «розничная доля» за unit (для конструкторов)
    low_stock_threshold: float = 5.0

@dataclass
class StockItem:
    spec: IngredientSpec
    qty: float

# Хот-дог
@dataclass(frozen=True)
class HotDog:
    name: str
    components: Dict[str, float]   # ингредиент -> количество (в unit)
    base_markup: float = 1.0

# Заказ
@dataclass
class OrderLine:
    hotdog: HotDog
    qty: int
    revenue: float
    cost: float
    discount_applied: float

@dataclass
class Order:
    id: str
    created_at: float
    lines: List[OrderLine] = field(default_factory=list)
    total_revenue: float = 0.0
    total_cost: float = 0.0
    payment: str = "N/A"
