from __future__ import annotations

class PaymentStrategy:
    def pay(self, amount: float) -> None: ...

class CashPayment(PaymentStrategy):
    def pay(self, amount: float) -> None:
        print(f"[ОПЛАТА/НАЛ] Принято: {amount:.2f} руб.")

class CardPayment(PaymentStrategy):
    def pay(self, amount: float) -> None:
        print(f"[ОПЛАТА/КАРТА] Списано: {amount:.2f} руб.")
