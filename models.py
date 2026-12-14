"""The 'things' in a garage."""
from helpers import clean_reg, now

STATUSES = ["Received", "Inspected", "In Repair", "Ready", "Delivered"]


class GarageError(Exception):
    """Raise this when a garage rule is broken."""


class Vehicle:
    def __init__(self, reg_no, model, owner, phone):
        self.reg_no = clean_reg(reg_no)
        self.model = model
        self.owner = owner
        self.phone = phone

    def to_dict(self):
        return self.__dict__.copy()

    @classmethod
    def from_dict(cls, data):
        return cls(**data)

    def __str__(self):
        return f"{self.reg_no} | {self.model} | {self.owner} | {self.phone}"


class JobCard:
    """One visit of one car."""

    def __init__(self, job_id, reg_no, problem):
        self.job_id = job_id
        self.reg_no = reg_no
        self.problem = problem
        self.status = STATUSES[0]
        self.created = now()
        self.parts_used = []   # e.g. {"name": ..., "qty": ..., "price": ...}
        self.labour = 0

    def next_status(self):
        # TODO: move one step along STATUSES; raise GarageError if Delivered
        raise NotImplementedError

    def total(self):
        # TODO: parts cost + labour
        raise NotImplementedError

    # TODO: write to_dict and from_dict (see Vehicle)
    def to_dict(self):
        return self.__dict__.copy()

    @classmethod
    def from_dict(cls, data):
        job = cls(data["job_id"], data["reg_no"], data["problem"])
        job.status = data["status"]
        job.created = data["created"]
        job.parts_used = data["parts_used"]
        job.labour = data["labour"]
        return job


class Part:
    def __init__(self, name, price, stock):
        self.name = name
        self.price = price
        self.stock = stock

    # TODO: use(qty), restock(qty), to_dict, from_dict

    def use(self, qty: int):
        if qty <= 0:
            raise GarageError("Quantity to use must be greater than 0.")

        if qty > self.stock:
            raise GarageError(f"Insufficient stock for {self.name}.\n Availabel: {self.stock:}, requested: {qty}")

        self.stock -= qty 

    def restock(self, qty: int):
        if qty <= 0:
            raise GarageError("Restock quantity must be greater than 0.")

        self.stock += qty

    def to_dict(self) -> dict:
        return self.__dict__.copy()

    @classmethod
    def from_dict(cls, data: dict) -> "Parts":
        return cls(**data)

