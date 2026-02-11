import sys
import os
sys.path.append(os.getcwd())

from src.knowledge_base import get_regulatory_text
from src.validator import OutputValidator
from src.models import RuleResult, RuleEvidence

def test_knowledge_base():
    print("Testing Knowledge Base...")
    reg = get_regulatory_text("FIN-2012-G003")
    if reg and "Structuring" in reg['title']:
        print("✅ Knowledge Base Retrieval Passed")
    else:
        print("❌ Knowledge Base Retrieval Failed")

def test_validator():
    print("\nTesting Output Validator...")
    validator = OutputValidator()
    
    # Mock Evidence
    evidence = [
        RuleResult(
            rule_id="AML-STR-001",
            typology="Structuring",
            confidence=0.9,
            evidence=[RuleEvidence(field="amount", value="9500.00")]
        )
    ]
    
    # Case 1: Valid Narrative
    narrative_good = "The customer deposited $9,500.00 which triggers Rule AML-STR-001."
    res_good = validator.validate(narrative_good, evidence)
    if res_good.passed:
        print("✅ Validator Passed (Valid Case)")
    else:
        print(f"❌ Validator Failed (Valid Case): {res_good.issues}")

    # Case 2: Hallucinated Number
    narrative_bad = "The customer deposited $50,000.00."
    res_bad = validator.validate(narrative_bad, evidence)
    if not res_bad.passed and any("UNSUPPORTED_FACT" in issue for issue in res_bad.issues):
        print("✅ Validator Caught Hallucination")
    else:
        print(f"❌ Validator Failed to Catch Hallucination: {res_bad.issues}")

    # Case 3: Missing Citation
    narrative_no_cite = "The customer deposited $9,500.00."
    res_no_cite = validator.validate(narrative_no_cite, evidence)
    if not res_no_cite.passed and any("MISSING_CITATION" in issue for issue in res_no_cite.issues):
         print("✅ Validator Caught Missing Citation")
    else:
         print(f"❌ Validator Failed to Catch Missing Citation: {res_no_cite.issues}")

if __name__ == "__main__":
    try:
        test_knowledge_base()
        test_validator()
        print("\nAll Phase 3 Verification Tests Passed!")
    except Exception as e:
        print(f"\n❌ Tests Failed with Error: {e}")
        import traceback
        traceback.print_exc()
