import sys
import os
import unittest
sys.path.append(os.getcwd())

from src.risk_engine import RiskEngine
from src.validator import OutputValidator, ValidationResult
from src.models import RuleResult, RuleEvidence
from src.knowledge_base import get_regulatory_chunk

class TestPhase6(unittest.TestCase):
    def test_risk_breakdown(self):
        print("\nTesting Risk Breakdown...")
        re = RiskEngine()
        hits = [RuleResult(rule_id="R1", typology="Structuring", confidence=0.9, evidence=[])]
        cycles = ["cycle1"]
        anomalies = [{"id": 1}]
        
        breakdown = re.calculate_risk_score(hits, cycles, anomalies)
        
        print(f"Total: {breakdown.total_score}")
        print(f"Components: {breakdown.components}")
        
        self.assertIsInstance(breakdown.total_score, float)
        self.assertIsInstance(breakdown.components, dict)
        self.assertIn("Structuring", breakdown.components)
        self.assertIn("Graph Network Risk", breakdown.components)
        
    def test_validator_messages(self):
        print("\nTesting Validator Messages...")
        val = OutputValidator()
        # Mock narrative with missing citation
        narrative = "Suspicious activity detected."
        # Mock evidence requiring citation
        # We need a rule that actually maps to a citation in the registry
        # Let's use StructuringRule ID
        results = [RuleResult(rule_id="AML-STR-001", typology="Structuring", confidence=0.9, evidence=[])]
        
        res = val.validate(narrative, results)
        
        print(f"Issues found: {res.issues}")
        self.assertFalse(res.passed)
        # Check for new user-friendly message
        self.assertTrue(any("Regulatory Basis" in issue for issue in res.issues))

    def test_rich_metadata(self):
        print("\nTesting Rich Metadata...")
        chunk = get_regulatory_chunk("FIN-2012-G003", "II.A")
        
        print(f"Metadata: {chunk}")
        self.assertIsNotNone(chunk)
        self.assertIn("plain_english", chunk)
        self.assertIn("authority", chunk)
        self.assertEqual(chunk['authority'], "FinCEN (U.S. Treasury)")

if __name__ == "__main__":
    unittest.main()
