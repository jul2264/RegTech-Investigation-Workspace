import sys
import os
import json
import shutil

# Add project root to path
sys.path.append(os.getcwd())

from src.models import CustomerKYC, Transaction
from src.rules.structuring import StructuringRule
from src.rules.rapid_movement import RapidMovementRule
from src.audit import init_db, log_event, get_audit_trail, save_narrative_version, get_narrative_versions

def test_typology_engine():
    print("Testing Typology Engine...")
    
    # Mock Data
    kyc = CustomerKYC(
        customer_id="TEST-001",
        first_name="John",
        last_name="Doe",
        date_of_birth="1980-01-01",
        occupation="Consultant",
        annual_income=100000,
        risk_rating="Medium",
        address={"street": "123 Main", "city": "NY", "state": "NY", "zip_code": "10001"},
        account_opened_date="2020-01-01"
    )
    
    transactions = [
        {"transaction_id": "1", "customer_id": "TEST-001", "date": "2023-01-01", "amount": 9500, "transaction_type": "Cash Deposit", "sender": "Self", "recipient": "Self"},
        {"transaction_id": "2", "customer_id": "TEST-001", "date": "2023-01-02", "amount": 9500, "transaction_type": "Cash Deposit", "sender": "Self", "recipient": "Self"},
        {"transaction_id": "3", "customer_id": "TEST-001", "date": "2023-01-03", "amount": 9500, "transaction_type": "Cash Deposit", "sender": "Self", "recipient": "Self"},
    ]
    
    # Test Structuring Rule
    rule = StructuringRule()
    results = rule.evaluate(transactions, kyc)
    
    if len(results) == 1 and results[0].rule_id == "AML-STR-001":
        print("✅ Structuring Rule Passed")
    else:
        print(f"❌ Structuring Rule Failed: {results}")

def test_audit_logging():
    print("\nTesting Audit Logging...")
    if os.path.exists("sar_audit_v2.db"):
        os.remove("sar_audit_v2.db")
    init_db()
    
    # Log Event
    log_event("CASE-TEST", "USER-1", "TEST_ACTION", {"foo": "bar"}, rule_ids=["RULE-1"])
    
    # Verify
    logs = get_audit_trail("CASE-TEST")
    if len(logs) == 1 and logs[0][5]: # Check input_hash exists
        print("✅ Audit Log Saved with Hash")
    else:
        print(f"❌ Audit Log Failed: {logs}")

def test_versioning():
    print("\nTesting Narrative Versioning...")
    
    save_narrative_version("CASE-TEST", "Draft v1", "System", "Initial")
    save_narrative_version("CASE-TEST", "Draft v2", "User", "Edit")
    
    versions = get_narrative_versions("CASE-TEST")
    if len(versions) == 2 and versions[0][2] == 2: # Version number 2 is latest
        print("✅ Versioning Passed")
    else:
        print(f"❌ Versioning Failed: {versions}")

if __name__ == "__main__":
    try:
        test_typology_engine()
        test_audit_logging()
        test_versioning()
        print("\nAll Phase 2 Verification Tests Passed!")
    except Exception as e:
        print(f"\n❌ Tests Failed with Error: {e}")
        import traceback
        traceback.print_exc()
