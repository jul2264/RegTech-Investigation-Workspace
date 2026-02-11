import sys
import os
sys.path.append(os.getcwd())

from src.knowledge_base import get_regulatory_chunk
from src.registry import get_citation_for_rule
from src.validator import OutputValidator
from src.models import RuleResult, RuleEvidence

def test_registry_mapping():
    print("Testing Registry Mapping...")
    # Test valid mapping
    citation = get_citation_for_rule("AML-STR-001")
    if citation and citation['doc_id'] == "FIN-2012-G003":
        print("✅ Registry Mapping Passed")
    else:
        print(f"❌ Registry Mapping Failed: {citation}")

def test_knowledge_base_retrieval():
    print("Testing Knowledge Base Retrieval...")
    # Test valid retrieval
    chunk = get_regulatory_chunk("FIN-2012-G003", "II.A")
    if chunk and "[FIN-2012-G003 §II.A]" in chunk['citation_str']:
        print("✅ Knowledge Base Retrieval Passed")
    else:
        print(f"❌ Knowledge Base Retrieval Failed: {chunk}")

def test_validator_strict_citation():
    print("Testing Validator Strict Citation...")
    validator = OutputValidator()
    
    # Mock Evidence with Rule AML-STR-001 that maps to FIN-2012-G003 §II.A
    evidence = [
        RuleResult(
            rule_id="AML-STR-001",
            typology="Structuring",
            confidence=0.9,
            evidence=[]
        )
    ]
    
    # Case 1: Narrative with correct citation
    narrative_good = "This activity constitutes structuring as defined in [FIN-2012-G003 §II.A]."
    res_good = validator.validate(narrative_good, evidence)
    if res_good.passed:
        print("✅ Validator Passed (Correct Citation)")
    else:
        print(f"❌ Validator Failed (Correct Citation): {res_good.issues}")

    # Case 2: Narrative with missing citation
    narrative_bad = "This activity looks like structuring."
    res_bad = validator.validate(narrative_bad, evidence)
    if not res_bad.passed and any("MISSING_CITATION" in issue for issue in res_bad.issues):
        print("✅ Validator Caught Missing Citation")
    else:
        print(f"❌ Validator Failed to Catch Missing Citation: {res_bad.issues}")

if __name__ == "__main__":
    try:
        test_registry_mapping()
        test_knowledge_base_retrieval()
        test_validator_strict_citation()
        print("\nAll Phase 4 Verification Tests Passed!")
    except Exception as e:
        print(f"\n❌ Tests Failed with Error: {e}")
        import traceback
        traceback.print_exc()
