import os
from garage import Garage
from models import GarageError

TEST_FILE = "test_garage_data.json"
if os.path.exists(TEST_FILE):
    os.remove(TEST_FILE)

g = Garage(TEST_FILE)
g.register_vehicle("RJ14 AB 1234", "Swift", "Aarav", "9876543210")
g.add_part("Oil Filter", 300, 5)
job = g.open_job("RJ14 AB 1234", "Regular service")
g.add_part_to_job(job.job_id, "Oil Filter", 2)

# 1. Trying to bill while status is still "Received" should raise GarageError
try:
    g.make_bill(job.job_id, 500)
    assert False, "Should have raised GarageError when job is not Ready"
except GarageError as e:
    print(f"Caught expected error: {e}")

# 2. Advance status: Received -> Inspected -> In Repair -> Ready
g.update_status(job.job_id)
g.update_status(job.job_id)
g.update_status(job.job_id)
assert job.status == "Ready"

# 3. Make bill: 2 parts at 300 + 500 labour = 1100
billed_job = g.make_bill(job.job_id, 500)
assert billed_job.total() == 1100, f"Expected 1100, got {billed_job.total()}"

# 4. Verify persistence after restart
del g
g2 = Garage(TEST_FILE)
assert g2.jobs[1].labour == 500
assert g2.jobs[1].total() == 1100

print("All Step 5 (Billing) tests passed!")
