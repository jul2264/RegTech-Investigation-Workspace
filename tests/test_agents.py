import unittest
import sys
import os
sys.path.append(os.getcwd())

from src.models import CustomerKYC, RuleResult
from src.agents import AgenticCommittee

class TestAgenticCommittee(unittest.TestCase):
    def setUp(self):
        # We can't easily test the LLM without an API key, but we can test the structure
        self.committee = AgenticCommittee(llm=None) # Should return fallback
        self.kyc = CustomerKYC(
            customer_id="TEST-001",
            first_name="Test",
            last_name="User",
            date_of_birth="1990-01-01",
            occupation="Teacher",
            annual_income=50000.0,
            risk_rating="Low",
            address={"street": "123", "city": "NYC", "state": "NY", "zip_code": "10001", "country": "US"},
            account_opened_date="2020-01-01"
        )

    def test_fallback_behavior(self):
        """Test that it handles missing API key gracefully"""
        print("\n🕵️ Testing Agentic Committee Fallback...")
        result = self.committee.run_debate(self.kyc, "Summary", [])
        
        self.assertIn("prosecutor", result)
        self.assertIn("defense", result)
        self.assertIn("judge", result)
        self.assertEqual(result["prosecutor"], "AI Model not initialized (Missing API Key).")
        print("Fallback Logic: PASSED")

if __name__ == "__main__":
    unittest.main()
