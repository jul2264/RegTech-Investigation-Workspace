import sys
import os
import unittest
import json
sys.path.append(os.getcwd())

from src.registry import get_rule_definition, get_citation_for_rule
from src.generation import generate_sar
from src.validator import OutputValidator
from src.models import RuleResult, RuleEvidence

class TestPhase7(unittest.TestCase):
    def test_rich_registry(self):
        print("\nTesting Rich Registry...")
        rule_def = get_rule_definition("AML-STR-001")
        self.assertIsNotNone(rule_def)
        print(f"Rule Name: {rule_def.name}")
        print(f"Plain English: {rule_def.plain_english}")
        self.assertEqual(rule_def.jurisdiction, "US")
        
    def test_structured_generation(self):
        print("\nTesting Structured Generation (Mock)...")
        # Mock inputs
        kyc = {"id": "C1"}
        txs = [{"id": "T1", "amount": 9000}]
        hits = []
        res = generate_sar(kyc, txs, hits, "guidance")
        
        print(f"Keys returned: {res.keys()}")
        self.assertIn("compliance_checklist", res)
        self.assertIn("citations_used", res)
        self.assertIn("risk_summary", res)
        
    def test_humanized_validation(self):
        print("\nTesting Humanized Validation...")
        val = OutputValidator()
        narrative = "The customer structured transactions. Transaction value $12,345.00 was suspicious."
        
        # 1. Missing Citation Test
        # Create a hit that requires citation
        hit = RuleResult(rule_id="AML-STR-001", typology="Structuring", confidence=0.9, evidence=[])
        res = val.validate(narrative, [hit])
        
        print(f"Issues (Citation): {res.issues}")
        self.assertTrue(any("Regulatory reference for Structuring is required" in i for i in res.issues))
        
        # 2. Unsupported Fact Test
        # 12,345 is in narrative but not in evidence
        self.assertTrue(any("Transaction value $12,345.00 was mentioned" in i for i in res.issues))

if __name__ == "__main__":
    unittest.main()
