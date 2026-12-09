"""Ready-made helper functions. Use these everywhere."""
import json
import os
from datetime import datetime


def ask_text(prompt):
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("This cannot be empty.")


def ask_number(prompt, minimum=0):
    while True:
        try:
            value = int(input(prompt))
            if value >= minimum:
                return value
            print(f"Enter {minimum} or more.")
        except ValueError:
            print("Enter a whole number.")


def clean_reg(reg_no):
    """'rj 14 ab-1234' -> 'RJ14AB1234'"""
    return reg_no.upper().replace(" ", "").replace("-", "")


def now():
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def load_data(path):
    if not os.path.exists(path):
        return {"vehicles": [], "jobs": [], "parts": []}
    try:
        with open(path) as file:
            return json.load(file)
    except json.JSONDecodeError:
        os.replace(path, path + ".bak")
        print("Data file was damaged. A backup was kept.")
        return {"vehicles": [], "jobs": [], "parts": []}


def save_data(path, data):
    with open(path, "w") as file:
        json.dump(data, file, indent=4)
