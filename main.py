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

def add_part(garage):
    part = garage.add_part(
        ask_text("Part name: "),
        ask_number("Price: ", minimum=1),
        ask_number("Initial stock: ", minimum=1))
    print(f"Added part: {part.name} (Price: {part.price}, Stock: {part.stock})")


def new_job(garage):
    job = garage.open_job(ask_text("Reg no: "), ask_text("Problem: "))
    print(f"Opened Job #{job.job_id} for {job.reg_no} [{job.status}]")


def advance_status(garage):
    job = garage.update_status(ask_number("Job ID: ", minimum=1))
    print(f"Job #{job.job_id} status updated to: {job.status}")


def use_part(garage):
    job = garage.add_part_to_job(
        ask_number("Job ID: ", minimum=1),
        ask_text("Part name: "),
        ask_number("Quantity: ", minimum=1))
    print(f"Added part to Job #{job.job_id}. Current total: {job.total()}")


def bill_job(garage):
    job = garage.make_bill(
        ask_number("Job ID: ", minimum=1),
        ask_number("Labour charge: ", minimum=0))
    print(f"\n--- BILL FOR JOB #{job.job_id} ({job.reg_no}) ---")
    print(f"Problem: {job.problem}")
    for item in job.parts_used:
        line_cost = item["qty"] * item["price"]
        print(f"  {item['name']} x{item['qty']} @ {item['price']} = {line_cost}")
    print(f"  Labour: {job.labour}")
    print(f"TOTAL: {job.total()}")


def history(garage):
    jobs = garage.service_history(ask_text("Reg no: "))
    if not jobs:
        print("No service history found for this vehicle.")
        return
    for job in jobs:
        print(f"Job #{job.job_id} | {job.created} | {job.problem} | {job.status} | Total: {job.total()}")


def main():
    garage = Garage()
    menu = {
        "1": ("Register vehicle", register),
        "2": ("Find vehicle", search),
        "3": ("Add part to stock",add_part),
        "4":("Open Job",new_job),
        "5":("Update the job status",advance_status),
        "6": ("Add part to job", use_part),
        "7": ("Make bill", bill_job),
        "8": ("Service history", history),
    }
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
