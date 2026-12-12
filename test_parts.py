import os
from garage import Garage
from models import GarageError

TEST_FILE = "test_garage_data.json"

# Clean up any leftover test file from previous runs
if os.path.exists(TEST_FILE):
    os.remove(TEST_FILE)

# --- PART 1: Add parts and test stock rules ---
print("=== Step 1: Creating garage and adding parts ===")
g1 = Garage(TEST_FILE)
g1.add_part("Oil Filter", 12.50, 5)
g1.add_part("Brake Pads", 45.00, 2)

# Test using stock
g1.parts["Oil Filter"].use(2)
assert g1.parts["Oil Filter"].stock == 3, "Stock should be 3 after using 2"

# Test restocking
g1.parts["Oil Filter"].restock(4)
assert g1.parts["Oil Filter"].stock == 7, "Stock should be 7 after restocking 4"

# Save the updated stock counts
g1.save()

# Test error handling (0 or negative quantities, and insufficient stock)
for bad_qty in [0, -3]:
    try:
        g1.parts["Oil Filter"].use(bad_qty)
        assert False, f"Should have raised GarageError for use({bad_qty})"
    except GarageError:
        pass

    try:
        g1.parts["Oil Filter"].restock(bad_qty)
        assert False, f"Should have raised GarageError for restock({bad_qty})"
    except GarageError:
        pass

try:
    g1.parts["Brake Pads"].use(5)  # Only 2 in stock
    assert False, "Should have raised GarageError when stock is too low"
except GarageError as e:
    print(f"Caught expected error: {e}")


# --- PART 2: Simulate restarting the program ---
print("\n=== Step 2: Simulating program restart ===")
del g1  # Destroy the old Garage object in memory

# Create a brand new Garage instance loading from the same JSON file
g2 = Garage(TEST_FILE)

assert "Oil Filter" in g2.parts, "Oil Filter did not persist after restart!"
assert "Brake Pads" in g2.parts, "Brake Pads did not persist after restart!"
assert g2.parts["Oil Filter"].stock == 7, f"Expected stock 7, got {g2.parts['Oil Filter'].stock}"
assert g2.parts["Brake Pads"].price == 45.00, "Price did not persist properly!"

print("Loaded parts after restart:")
for name, part in g2.parts.items():
    print(f" - {name}: price={part.price}, stock={part.stock}")

print("\nAll tests passed!")
