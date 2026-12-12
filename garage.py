"""Garage rules. No input() in this file."""
from helpers import clean_reg, load_data, save_data
from models import GarageError, Vehicle

from helpers import clean_reg, load_data, save_data
from models import GarageError, Vehicle, Part


class Garage:
    def __init__(self, path="garage_data.json"):
        self.path = path
        data = load_data(path)
        self.vehicles = {v["reg_no"]: Vehicle.from_dict(v) for v in data["vehicles"]}
        self.jobs = {}    # TODO: load job cards
        self.parts = {
            p["name"]:Part.from_dict(p) for p in data.get("parts",[])
        }  

    def save(self):
        # TODO: also save jobs and parts
        save_data(self.path, {
            "vehicles": [v.to_dict() for v in self.vehicles.values()],
            "jobs": [],
            "parts": [p.to_dict() for p in self.parts.values()],
        })

    # --- worked example ---
    def register_vehicle(self, reg_no, model, owner, phone):
        vehicle = Vehicle(reg_no, model, owner, phone)
        if vehicle.reg_no in self.vehicles:
            raise GarageError("Vehicle already registered.")
        self.vehicles[vehicle.reg_no] = vehicle
        self.save()
        return vehicle

    def find_vehicle(self, reg_no):
        reg_no = clean_reg(reg_no)
        if reg_no not in self.vehicles:
            raise GarageError("Vehicle not found.")
        return self.vehicles[reg_no]

    # --- your turn ---
    def open_job(self, reg_no, problem):
        raise NotImplementedError

    def update_status(self, job_id):
        raise NotImplementedError

    def add_part_to_job(self, job_id, part_name, qty):
        raise NotImplementedError

    def make_bill(self, job_id, labour):
        raise NotImplementedError

    def service_history(self, reg_no):
        raise NotImplementedError

    def add_part(self, name, price, stock):
        part = Part(name, price, stock)
        self.parts[name] = part 
        self.save()
        return  part
