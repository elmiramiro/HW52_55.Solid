from view import ConsoleView
from controller import KioskController

def main():
    view = ConsoleView()
    ctl = KioskController(view)

    while True:
        print("\n===== КИОСК ХОТ-ДОГОВ =====")
        print("1) Сделать заказ")
        print("2) Показать склад")
        print("3) Отчёт (продажи/выручка/прибыль)")
        print("4) Выход")
        cmd = input("> ").strip()
        if cmd == "1":
            try: ctl.place_order()
            except Exception as e: view.error(str(e))
        elif cmd == "2":
            ctl.show_inventory()
        elif cmd == "3":
            ctl.show_report()
        elif cmd == "4":
            print("До встречи!"); break
        else:
            print("Команда не распознана.")

if __name__ == "__main__":
    main()
