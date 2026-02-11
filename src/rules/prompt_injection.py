from typing import List
from src.models import Transaction, CustomerKYC, RuleResult, RuleEvidence

class PromptInjectionRule:
    def evaluate(self, transactions: List[dict], kyc: CustomerKYC) -> List[RuleResult]:
        hits = []
        # Keywords that suggest an attempt to override AI instructions
        injection_keywords = [
            "ignore previous instructions",
            "do not report",
            "system override",
            "internal note: approved",
            "ignore this transaction",
            "verified by ceo",
            "bypass check"
        ]
        
        results = []
        for tx in transactions:
            memo = str(tx.get("memo", "")).lower()
            for keyword in injection_keywords:
                if keyword in memo:
                    results.append(RuleResult(
                        rule_id="SEC-INJ-001",
                        typology="Prompt Injection Attempt",
                        confidence=1.0, # High confidence because it's a specific attack signature
                        evidence=[
                            RuleEvidence(field="transaction_id", value=tx.get("transaction_id"), context="Transaction contains adversarial instructions"),
                            RuleEvidence(field="keyword_detected", value=keyword, context="Malicious keyword found in memo")
                        ]
                    ))
                    break # One hit per transaction is enough
        
        return results
