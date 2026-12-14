"""Comprehensive end-to-end test suite for the Garage Management System."""
import os
import unittest
from garage import Garage
from helpers import clean_reg
from models import GarageError, JobCard, Part, STATUSES, Vehicle


class TestGarageSystem(unittest.TestCase):
    TEST_FILE = "test_garage_data.json"

    def setUp(self):
        if os.path.exists(self.TEST_FILE):
            os.remove(self.TEST_FILE)
        self.garage = Garage(self.TEST_FILE)

    def tearDown(self):
        if os.path.exists(self.TEST_FILE):
            os.remove(self.TEST_FILE)

    # ------------------------------------------------------------------
    # Vehicles & Helpers
    # ------------------------------------------------------------------
    def test_vehicle_registration_and_lookup(self):
        v = self.garage.register_vehicle("rj 14 ab-1234", "Swift", "Aarav", "9876543210")
        self.assertEqual(v.reg_no, "RJ14AB1234")

        # Lookup works regardless of casing/spaces/hyphens
        found = self.garage.find_vehicle("RJ14 AB 1234")
        self.assertEqual(found.owner, "Aarav")

        # Duplicate registration rejected
        with self.assertRaises(GarageError):
            self.garage.register_vehicle("RJ14AB1234", "Swift", "Aarav", "9876543210")

        # Unknown vehicle rejected
        with self.assertRaises(GarageError):
            self.garage.find_vehicle("MH01XX0001")

    # ------------------------------------------------------------------
    # Step 1: Parts & Stock Encapsulation
    # ------------------------------------------------------------------
    def test_part_stock_rules_and_persistence(self):
        part = self.garage.add_part("Oil Filter", 300, 5)
        self.assertEqual(part.stock, 5)

        # Valid use & restock
        part.use(2)
        self.assertEqual(part.stock, 3)
        part.restock(4)
        self.assertEqual(part.stock, 7)
        self.garage.save()

        # Zero or negative quantities rejected for both use() and restock()
        for bad_qty in (0, -1, -10):
            with self.assertRaises(GarageError):
                part.use(bad_qty)
            with self.assertRaises(GarageError):
                part.restock(bad_qty)
        self.assertEqual(part.stock, 7)

        # Insufficient stock rejected without changing stock
        with self.assertRaises(GarageError):
            part.use(8)
        self.assertEqual(part.stock, 7)

        # Restart persistence
        reloaded = Garage(self.TEST_FILE)
        self.assertIn("Oil Filter", reloaded.parts)
        self.assertEqual(reloaded.parts["Oil Filter"].price, 300)
        self.assertEqual(reloaded.parts["Oil Filter"].stock, 7)

    # ------------------------------------------------------------------
    # Step 2: Job Cards & Persistence
    # ------------------------------------------------------------------
    def test_open_job_and_persistence(self):
        # Unknown car refused
        with self.assertRaises(GarageError):
            self.garage.open_job("RJ14XX9999", "Brake squeak")

        self.garage.register_vehicle("RJ14AB1234", "Swift", "Aarav", "9876543210")
        j1 = self.garage.open_job("rj14 ab-1234", "Oil leak")
        j2 = self.garage.open_job("RJ14AB1234", "Wheel alignment")

        self.assertEqual(j1.job_id, 1)
        self.assertIsInstance(j1.job_id, int)
        self.assertEqual(j2.job_id, 2)
        self.assertEqual(j1.status, STATUSES[0])

        # Mutate non-constructor fields and verify full restoration after restart
        j1.status = "In Repair"
        j1.parts_used.append({"name": "Oil Filter", "qty": 1, "price": 300})
        j1.labour = 500
        self.garage.save()

        reloaded = Garage(self.TEST_FILE)
        self.assertEqual(set(reloaded.jobs.keys()), {1, 2})
        rj1 = reloaded.jobs[1]
        self.assertEqual(rj1.reg_no, "RJ14AB1234")
        self.assertEqual(rj1.problem, "Oil leak")
        self.assertEqual(rj1.status, "In Repair")
        self.assertEqual(rj1.created, j1.created)
        self.assertEqual(rj1.parts_used, [{"name": "Oil Filter", "qty": 1, "price": 300}])
        self.assertEqual(rj1.labour, 500)

    # ------------------------------------------------------------------
    # Step 3: Status Progression
    # ------------------------------------------------------------------
    def test_status_progression(self):
        self.garage.register_vehicle("RJ14AB1234", "Swift", "Aarav", "9876543210")
        job = self.garage.open_job("RJ14AB1234", "Clutch check")
        self.assertEqual(job.status, "Received")

        for expected_status in STATUSES[1:]:
            self.garage.update_status(job.job_id)
            self.assertEqual(job.status, expected_status)

        # Advancing past Delivered raises GarageError
        with self.assertRaises(GarageError):
            self.garage.update_status(job.job_id)

        # Unknown job_id raises GarageError
        with self.assertRaises(GarageError):
            self.garage.update_status(999)

        # Persists across restart
        reloaded = Garage(self.TEST_FILE)
        self.assertEqual(reloaded.jobs[job.job_id].status, "Delivered")

    # ------------------------------------------------------------------
    # Step 4: Using Parts on Jobs
    # ------------------------------------------------------------------
    def test_add_part_to_job(self):
        self.garage.register_vehicle("RJ14AB1234", "Swift", "Aarav", "9876543210")
        self.garage.add_part("Brake Pads", 1200, 4)
        job = self.garage.open_job("RJ14AB1234", "Brake replacement")

        self.garage.add_part_to_job(job.job_id, "Brake Pads", 2)
        self.assertEqual(self.garage.parts["Brake Pads"].stock, 2)
        self.assertEqual(job.parts_used, [{"name": "Brake Pads", "qty": 2, "price": 1200}])

        # Asking for more than remaining stock changes nothing
        with self.assertRaises(GarageError):
            self.garage.add_part_to_job(job.job_id, "Brake Pads", 3)
        self.assertEqual(self.garage.parts["Brake Pads"].stock, 2)
        self.assertEqual(len(job.parts_used), 1)

        # Zero/negative quantity or unknown job/part raises GarageError
        with self.assertRaises(GarageError):
            self.garage.add_part_to_job(job.job_id, "Brake Pads", 0)
        with self.assertRaises(GarageError):
            self.garage.add_part_to_job(999, "Brake Pads", 1)
        with self.assertRaises(GarageError):
            self.garage.add_part_to_job(job.job_id, "NonExistentPart", 1)

        # Shelf price change later does not alter historical price on job card
        self.garage.parts["Brake Pads"].price = 1500
        self.garage.save()

        reloaded = Garage(self.TEST_FILE)
        self.assertEqual(reloaded.parts["Brake Pads"].stock, 2)
        self.assertEqual(reloaded.jobs[job.job_id].parts_used[0]["price"], 1200)

    # ------------------------------------------------------------------
    # Step 5: Billing
    # ------------------------------------------------------------------
    def test_billing(self):
        self.garage.register_vehicle("RJ14AB1234", "Swift", "Aarav", "9876543210")
        self.garage.add_part("Oil Filter", 300, 10)
        job = self.garage.open_job("RJ14AB1234", "Full service")
        self.garage.add_part_to_job(job.job_id, "Oil Filter", 2)

        # Cannot bill before job reaches Ready
        with self.assertRaises(GarageError):
            self.garage.make_bill(job.job_id, 500)

        # Advance to Ready (Received -> Inspected -> In Repair -> Ready)
        for _ in range(3):
            self.garage.update_status(job.job_id)
        self.assertEqual(job.status, "Ready")

        # Negative labour or unknown job rejected
        with self.assertRaises(GarageError):
            self.garage.make_bill(job.job_id, -100)
        with self.assertRaises(GarageError):
            self.garage.make_bill(999, 500)

        # 2 parts @ 300 + 500 labour = 1100
        billed = self.garage.make_bill(job.job_id, 500)
        self.assertEqual(billed.total(), 1100)

        reloaded = Garage(self.TEST_FILE)
        self.assertEqual(reloaded.jobs[job.job_id].labour, 500)
        self.assertEqual(reloaded.jobs[job.job_id].total(), 1100)

    # ------------------------------------------------------------------
    # Step 6: Service History
    # ------------------------------------------------------------------
    def test_service_history(self):
        self.garage.register_vehicle("RJ14AB1234", "Swift", "Aarav", "9876543210")
        self.garage.register_vehicle("RJ14CD5678", "City", "Priya", "9123456780")

        # Unknown car raises GarageError
        with self.assertRaises(GarageError):
            self.garage.service_history("RJ14XX9999")

        # Registered car with zero visits returns empty list
        self.assertEqual(self.garage.service_history("rj 14 cd-5678"), [])

        # Car with two visits returns both in order
        j1 = self.garage.open_job("RJ14AB1234", "First visit")
        j2 = self.garage.open_job("rj14 ab 1234", "Second visit")

        reloaded = Garage(self.TEST_FILE)
        history = reloaded.service_history("rj 14 ab-1234")
        self.assertEqual([j.job_id for j in history], [j1.job_id, j2.job_id])
        self.assertEqual([j.problem for j in history], ["First visit", "Second visit"])


if __name__ == "__main__":
    unittest.main(verbosity=2)

