from __future__ import annotations
from pathlib import Path
from time import time
from models import IngredientSpec, StockItem, HotDog, Order, OrderLine
from inventory import Inventory, ConsoleLowStockNotifier
from builders import HotDogBuilder, HotDogFactory
from pricing import PricingService, TieredDiscount
from payments import CashPayment, CardPayment, PaymentStrategy
from repo import OrderRepository
from reporting import ReportingService
from view import ConsoleView

class KioskController:
    """Фасад/контроллер: сценарии — заказ, склад, отчёт."""
    def __init__(self, view: ConsoleView):
        self.view = view

        # каталог ингредиентов и стартовые остатки
        specs = {
            "булочка": IngredientSpec("булочка", "шт", 10, 25, 5),
            "сосиска": IngredientSpec("сосиска", "шт", 25, 50, 5),
            "кетчуп": IngredientSpec("кетчуп", "порц", 2, 5, 10),
            "горчица": IngredientSpec("горчица", "порц", 2, 5, 10),
            "майонез": IngredientSpec("майонез", "порц", 2, 5, 10),
            "лук сладкий": IngredientSpec("лук сладкий", "г", 0.03, 0.10, 100),
            "халапеньо": IngredientSpec("халапеньо", "г", 0.20, 0.50, 50),
            "чили": IngredientSpec("чили", "г", 0.15, 0.40, 50),
            "огурец солёный": IngredientSpec("огурец солёный", "г", 0.05, 0.20, 100),
        }
        stock = {n: StockItem(specs[n], q) for n, q in {
            "булочка": 40, "сосиска": 40, "кетчуп": 80, "горчица": 80, "майонез": 80,
            "лук сладкий": 1500, "халапеньо": 500, "чили": 500, "огурец солёный": 1500
        }.items()}
        self.inventory = Inventory(stock)
        self.inventory.subscribe(ConsoleLowStockNotifier())

        self.pricing = PricingService(self.inventory, TieredDiscount([(3, 0.05), (5, 0.10), (10, 0.15)]))
        self.repo = OrderRepository(Path("./data/orders.jsonl"))
        self.reporting = ReportingService(self.repo)

    # ==== UI helpers ====
    def choose_payment(self) -> PaymentStrategy:
        while True:
            self.view.info("Способ оплаты: 1) Наличные  2) Карта")
            s = input("> ").strip()
            if s == "1": return CashPayment()
            if s == "2": return CardPayment()
            self.view.error("Введите 1 или 2.")

    def choose_hotdog(self) -> HotDog:
        self.view.info("Выберите рецепт: 1) Классик  2) Чили-дог  3) Халапеньо-дог  4) Собрать свой")
        s = input("> ").strip()
        if s == "1": return HotDogFactory.classic()
        if s == "2": return HotDogFactory.chili()
        if s == "3": return HotDogFactory.jalapeno()
        # Кастом
        b = HotDogBuilder()
        b.set_name(input("Название хот-дога (по умолчанию 'Кастом'): ").strip() or "Кастом")
        self.view.info("Добавить базу (булочка=1, сосиска=1)? [y/N]")
        if input("> ").strip().lower() == "y":
            b.add("булочка", 1).add("сосиска", 1)
        for s_name in ["майонез", "горчица", "кетчуп"]:
            self.view.info(f"Добавить {s_name}? [y/N]")
            if input("> ").strip().lower() == "y":
                b.add(s_name, 1)
        for t_name, unit in [("лук сладкий","г"), ("халапеньо","г"), ("чили","г"), ("огурец солёный","г")]:
            self.view.info(f"{t_name} (в {unit}), количество (пусто — пропустить):")
            val = input("> ").strip()
            if val:
                try:
                    q = float(val.replace(",", "."))
                    if q > 0: b.add(t_name, q)
                except ValueError:
                    self.view.error("Некорректное число, пропуск.")
        return b.build()

    # ==== сценарии ====
    def place_order(self):
        hd = self.choose_hotdog()
        qty = int(input("Сколько штук? > ").strip() or "1")
        req = {n: q * qty for n, q in hd.components.items()}
        if not self.inventory.has(req):
            self.view.error("Недостаточно ингредиентов."); return
        revenue, cost, disc = self.pricing.price_hotdog(hd, qty)
        self.view.show_order_result(revenue, cost, disc)

        payment = self.choose_payment()
        # списание склада
        self.inventory.reserve_and_consume(req)
        payment.pay(revenue)

        # сохранение
        from time import time
        order = Order(
            id=str(int(time()*1000)),
            created_at=time(),
            lines=[OrderLine(hd, qty, revenue, cost, disc)],
            total_revenue=revenue,
            total_cost=cost,
            payment=payment.__class__.__name__
        )
        self.repo.save(order)
        self.view.info("Заказ оформлен и сохранён.")

    def show_inventory(self):
        self.view.show_inventory(self.inventory.snapshot())

    def show_report(self):
        items, revenue, cost = self.reporting.summary()
        self.view.info("\n=== ОТЧЁТ ===")
        self.view.info(f"Продано: {items} шт.")
        self.view.info(f"Выручка: {revenue:.2f} руб.")
        self.view.info(f"Себестоимость: {cost:.2f} руб.")
        self.view.info(f"Прибыль: {revenue - cost:.2f} руб.\n")
