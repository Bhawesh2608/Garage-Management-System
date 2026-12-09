"""Run this file: python main.py"""
from garage import Garage
from helpers import ask_text
from models import GarageError


def register(garage):
    vehicle = garage.register_vehicle(
        ask_text("Reg no: "), ask_text("Model: "),
        ask_text("Owner: "), ask_text("Phone: "))
    print("Registered:", vehicle)


def search(garage):
    print(garage.find_vehicle(ask_text("Reg no: ")))


def main():
    garage = Garage()
    # TODO: add a function and a menu entry for each new feature
    menu = {"1": ("Register vehicle", register), "2": ("Find vehicle", search)}
    while True:
        print("\n=== GARAGE ===")
        for key, (label, _) in menu.items():
            print(f"{key}. {label}")
        print("0. Exit")
        choice = input("Choice: ").strip()
        if choice == "0":
            break
        if choice not in menu:
            print("Invalid choice.")
            continue
        try:
            menu[choice][1](garage)
        except GarageError as error:
            print("Error:", error)
        except NotImplementedError:
            print("Not built yet.")


if __name__ == "__main__":
    main()
