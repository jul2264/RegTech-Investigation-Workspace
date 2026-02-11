import re
from typing import List, Set
from src.models import RuleResult

class ValidationResult:
    def __init__(self, passed: bool, issues: List[str]):
        self.passed = passed
        self.issues = issues

class OutputValidator:
    def validate(self, narrative: str, rule_results: List[RuleResult]) -> ValidationResult:
        issues = []
        
        # 1. Validate Rule Citation (Strict Registry Check)
        for res in rule_results:
            # We no longer just check for Rule ID, we check for the REGULATORY CITATION
            # Logic: If rule triggers -> Narrative MUST contain the official Citation String
            from src.registry import get_citation_for_rule
            from src.knowledge_base import get_regulatory_chunk
            
            citation = get_citation_for_rule(res.rule_id)
            if citation:
                reg_chunk = get_regulatory_chunk(citation['doc_id'], citation['section_id'])
                if reg_chunk:
                    expected_cite = reg_chunk['citation_str'] # e.g., [FIN-2012-G003 §II.A]
                    if expected_cite not in narrative:
                        # Fallback check: maybe they wrote it out fully?
                        if citation['doc_id'] not in narrative:
                            issues.append(f"Regulatory reference for {res.typology} is required but missing. Please cite {expected_cite} in the Regulatory Basis section.")

        # 2. Validate Numeric Consistency (Simple Guardrail)
        # Extract numbers from narrative (ignoring dates, IDs, simple integers < 100)
        narrative_numbers = self._extract_significant_numbers(narrative)
        
        # Extract numbers from evidence
        evidence_numbers = self._extract_evidence_numbers(rule_results)
        
        # Check if narrative numbers exist in evidence (allow slight formatting diffs)
        for num in narrative_numbers:
            if not self._is_supported(num, evidence_numbers):
                issues.append(f"Transaction value ${num:,.2f} was mentioned but does not exist in the evidence set.")

        return ValidationResult(len(issues) == 0, issues)

    def _extract_significant_numbers(self, text: str) -> Set[float]:
        # Regex for currency-like numbers (e.g., 9,000.00, 10000)
        # Excludes 4-digit years (mostly) by range or context if possible, but keeping it simple for now.
        matches = re.findall(r'\$?\b\d{1,3}(?:,\d{3})*(?:\.\d+)?\b', text)
        significant = set()
        for m in matches:
            val_str = m.replace('$', '').replace(',', '')
            try:
                val = float(val_str)
                # Filter out years (1900-2030) and small counts (1-10) to reduce false positives in this mvp
                if (val < 1900 or val > 2030) and val > 50:
                    significant.add(val)
            except:
                pass
        return significant

    def _extract_evidence_numbers(self, results: List[RuleResult]) -> Set[float]:
        values = set()
        for res in results:
            for ev in res.evidence:
                # Try to parse all value fields as float
                val_str = str(ev.value).replace('$', '').replace(',', '')
                try:
                    val = float(val_str)
                    values.add(val)
                except:
                    pass
        return values

    def _is_supported(self, num: float, evidence_set: Set[float]) -> bool:
        # Check for exact match or close float match
        return any(abs(num - e) < 0.01 for e in evidence_set)
