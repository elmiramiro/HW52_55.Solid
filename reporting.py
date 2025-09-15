from __future__ import annotations
from typing import Tuple
from repo import OrderRepository

class ReportingService:
    def __init__(self, repo: OrderRepository):
        self.repo = repo

    def summary(self) -> Tuple[int, float, float]:
        orders = self.repo.load_all()
        items = sum(l["qty"] for o in orders for l in o["lines"])
        revenue = sum(o["total_revenue"] for o in orders)
        cost = sum(o["total_cost"] for o in orders)
        return int(items), float(revenue), float(cost)
