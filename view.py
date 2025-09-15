from __future__ import annotations
from models import HotDog, Order, OrderLine
from inventory import StockItem

class ConsoleView:
    W = 90

    def show_inventory(self, rows: list[StockItem]):
        print("\n=== СКЛАД ===")
        for it in rows:
            print(f"{it.spec.name:16} {it.qty:8.1f} {it.spec.unit:4} | "
                  f"закуп {it.spec.cost_price:.2f}/{it.spec.unit} | "
                  f"розн {it.spec.sell_price:.2f}/{it.spec.unit}")
        print("=============\n")

    def show_order_result(self, revenue: float, cost: float, discount: float):
        print(f"Скидка: {discount*100:.0f}% | К оплате: {revenue:.2f} | Себестоимость: {cost:.2f} | Прибыль: {revenue - cost:.2f}")

    def info(self, msg: str): print(msg)
    def error(self, msg: str): print(f"[ОШИБКА] {msg}")
