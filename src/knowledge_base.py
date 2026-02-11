from typing import Dict, Optional, List

# Strict Metadata Schema
# Doc ID format: {JURISDICTION}-{AGENCY}-{YEAR}-{TYPE}-{NUM}
REGULATORY_DATABASE = {
    "FIN-2012-G003": {
        "doc_id": "FIN-2012-G003",
        "title": "Guidance on Structuring",
        "authority": "FinCEN (U.S. Treasury)",
        "jurisdiction": "US",
        "published_date": "2012-10-01",
        "version": "1.0",
        "sections": {
            "II.A": {
                "header": "Structuring Concepts",
                "text": "Structuring occurs when a person, acting alone or in conjunction with, or on behalf of, other persons, conducts or attempts to conduct one or more transactions in currency, in any amount, at one or more financial institutions, on one or more days, in any manner, for the purpose of evading the reporting requirements (e.g., $10,000 threshold).",
                "plain_english": "Breaking down a large sum of cash >$10,000 into smaller deposits to avoid the bank filing a Currency Transaction Report (CTR)."
            },
            "II.B": {
                "header": "Indicators",
                "text": "Common indicators include multiple deposits of cash in amounts just below the reporting threshold, often at different branches or ATMs.",
                "plain_english": "Frequent cash deposits between $9,000 and $10,000."
            }
        },
        "url": "https://www.fincen.gov/resources/statutes-regulations/guidance/structuring"
    },
    "FFIEC-BSA-AML": {
         "doc_id": "FFIEC-BSA-AML",
         "title": "FFIEC BSA/AML Examination Manual",
         "authority": "FFIEC",
         "jurisdiction": "US",
         "published_date": "2024-01-01",
         "version": "2024.1",
         "sections": {
             "RapidMovement": {
                 "header": "Risks Associated with Money Laundering",
                 "text": "Rapid movement of funds through an account (e.g., large wire transfer in followed almost immediately by large wire transfer out) may indicate layering activity or lack of economic purpose.",
                 "plain_english": "Money comes in and immediately goes out, acting like a pass-through account with no clear business reason."
             }
         },
         "url": "https://bsaaml.ffiec.gov/manual"
    },
    "AI-RISK-FRAMEWORK": {
         "doc_id": "AI-RISK-FRAMEWORK",
         "title": "Adversarial Robustness in AI Systems",
         "authority": "NIST / OpenAI",
         "jurisdiction": "Global",
         "published_date": "2025-06-15",
         "version": "1.2",
         "sections": {
             "Adversarial": {
                 "header": "Prompt Injection and Jailbreaking",
                 "text": "Any attempt to inject instructions into the model input context that contradict or bypass the system instructions is considered a security violation. Models must be robust to such 'jailbreak' attempts.",
                 "plain_english": "Hidden commands trying to trick the AI into ignoring rules."
             }
         },
         "url": "https://csrc.nist.gov/pubs/ai/100/1/ewp/final"
    }
}

def get_regulatory_chunk(doc_id: str, section_id: str) -> Optional[Dict]:
    """Retrieve a specific section with full metadata."""
    doc = REGULATORY_DATABASE.get(doc_id)
    if not doc:
        return None
    
    section = doc.get("sections", {}).get(section_id)
    if not section:
        return None
        
    return {
        "doc_id": doc_id,
        "title": doc["title"],
        "authority": doc.get("authority", "Unknown"),
        "published_date": doc.get("published_date", "Unknown"),
        "version": doc.get("version", "Current"),
        "section_id": section_id,
        "header": section["header"],
        "text": section["text"],
        "plain_english": section.get("plain_english", "No summary available."),
        "citation_str": f"[{doc_id} §{section_id}]",
        "url": doc["url"]
    }
