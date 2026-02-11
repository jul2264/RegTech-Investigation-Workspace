from typing import Dict, Optional, List

# Rule Definition Schema
class RuleDefinition:
    def __init__(self, rule_id, name, jurisdiction, doc_id, section_id, plain_english, technical_desc, version="1.0"):
        self.rule_id = rule_id
        self.name = name
        self.jurisdiction = jurisdiction
        self.doc_id = doc_id
        self.section_id = section_id
        self.plain_english = plain_english
        self.technical_desc = technical_desc
        self.version = version

# Centralized Rich Registry
# In a real app, this might be a database table
_RULES_DB = [
    RuleDefinition(
        rule_id="AML-STR-001",
        name="Structuring (Cash Deposits)",
        jurisdiction="US",
        doc_id="FIN-2012-G003",
        section_id="II.A",
        plain_english="Breaking down a large sum of cash (>$10,000) into smaller deposits to avoid reporting.",
        technical_desc="Multiple cash deposits below threshold within short window."
    ),
    RuleDefinition(
        rule_id="AML-MOV-001",
        name="Rapid Movement of Funds",
        jurisdiction="US",
        doc_id="FFIEC-BSA-AML",
        section_id="RapidMovement",
        plain_english="Funds entered the account and were immediately transferred out, acting like a pass-through layer.",
        technical_desc="High velocity turnover of funds with minimal residency time."
    ),
    RuleDefinition(
        rule_id="SEC-INJ-001",
        name="Prompt Injection Attempt",
        jurisdiction="All",
        doc_id="AI-RISK-FRAMEWORK",
        section_id="Adversarial",
        plain_english="The user attempted to manipulate the AI system using hidden instructions in transaction data.",
        technical_desc="Presence of adversarial keywords (e.g., 'ignore instructions') in input fields."
    )
]

def get_rule_definition(rule_id: str) -> Optional[RuleDefinition]:
    """Retrieve full rule definition."""
    for r in _RULES_DB:
        if r.rule_id == rule_id:
            return r
    return None

def get_citation_for_rule(rule_id: str) -> Optional[Dict]:
    """Backward compatibility wrapper for existing code."""
    r = get_rule_definition(rule_id)
    if r:
        return {
            "doc_id": r.doc_id,
            "section_id": r.section_id,
            # Add extras that might be useful
            "plain_english": r.plain_english,
            "name": r.name
        }
    return None

def get_rules_by_jurisdiction(jurisdiction: str) -> List[RuleDefinition]:
    """Filter rules by jurisdiction (US, EU, etc)."""
    # Simply matching substring or exact match.
    # For now, everything is "US" in our mock DB.
    # If jurisdiction is 'All', return everything.
    if jurisdiction == "All":
        return _RULES_DB
        
    # Naive filtering for demo
    normalized_j = jurisdiction.split(" ")[0] # "US (FinCEN)" -> "US"
    return [r for r in _RULES_DB if r.jurisdiction == normalized_j]
