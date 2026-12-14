import os
from garage import Garage
from models import GarageError

TEST_FILE = "test_garage_data.json"

if os.path.exists(TEST_FILE):
    os.remove(TEST_FILE)

# --- Step 1: Register a car and test open_job ---
g1 = Garage(TEST_FILE)
g1.register_vehicle("RJ14 AB 1234", "Swift", "Aarav", "9876543210")

# 1. Unknown car should be refused
try:
    g1.open_job("RJ14 XX 9999", "Brake noise")
    assert False, "Should have raised GarageError for unknown car"
except GarageError as e:
    print(f"Caught expected error for unknown car: {e}")

# 2. Known car should create job_id = 1
job1 = g1.open_job("rj14ab1234", "Oil leak")
job2 = g1.open_job("RJ14 AB 1234", "Wheel alignment")

assert job1.job_id == 1 and isinstance(job1.job_id, int)
assert job2.job_id == 2
assert job1.reg_no == "RJ14AB1234" or job1.reg_no == "RJ14 AB 1234"  # Matches clean_reg output

# Modify non-constructor attributes to verify from_dict restores everything
job1.status = "In Repair"
job1.parts_used.append({"name": "Oil Filter", "qty": 1, "price": 12.50})
job1.labour = 500
g1.save()

# --- Step 2: Simulate program restart ---
del g1
g2 = Garage(TEST_FILE)

assert 1 in g2.jobs and 2 in g2.jobs, "Jobs did not persist after restart!"
reloaded_job1 = g2.jobs[1]

assert reloaded_job1.problem == "Oil leak"
assert reloaded_job1.status == "In Repair"
assert reloaded_job1.created == job1.created
assert reloaded_job1.parts_used == [{"name": "Oil Filter", "qty": 1, "price": 12.50}]
assert reloaded_job1.labour == 500

print(f"Reloaded Job #{reloaded_job1.job_id}: {reloaded_job1.reg_no} | {reloaded_job1.status} | Labour: {reloaded_job1.labour}")
print("All JobCard tests passed!")
