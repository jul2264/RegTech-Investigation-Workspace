from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field
from typing import List, Dict, Optional
from src.models import RuleResult

# Define the desired output structure (Expanded for Phase 7)
class SARStructuredOutput(BaseModel):
    narrative: str = Field(description="The full 5-part SAR narrative (Introduction, Subject, Activity, Suspicion, Conclusion)")
    rationale: str = Field(description="Brief explanation of reasoning")
    citations_used: List[str] = Field(description="List of specific regulatory citations referenced (e.g., 'FIN-2012-G003')")
    risk_summary: str = Field(description="A 1-sentence summary of the primary risk (e.g., 'High volume layering activity detected')")
    compliance_checklist: List[str] = Field(description="List of 5-7 key compliance elements verified (e.g., 'Customer ID verified', 'Threshold met')")

# Prompt Template (Modular & Structured)
SAR_PROMPT_TEMPLATE = """
You are an expert AML Compliance Officer. Write a Suspicious Activity Report (SAR) Narrative based on the provided data.

### STRICT CONSTRAINTS
1. **Factuality**: Use ONLY the provided data. Do not hallucinate.
2. **Evidence**: Reference specific Transaction IDs and Rule IDs.
3. **Tone**: specific, objective, chronological, and professional.
4. **Structure**: 
   - Introduction: Who, what, when, where, why.
   - Subject Profile: KYC details.
   - Activity Description: Chronological breakdown of transactions.
   - Reason for Suspicion: Connect rules (structuring, rapid movement) to regulatory guidance.
   - Conclusion: Summary and recommendation (File SAR).

### DATA INPUTS
**Customer Profile:**
{kyc_data}

**Triggered Methodologies / Rules (EVIDENCE):**
{evidence_context}

**Transaction Summary:**
{transaction_summary}

**Regulatory Guidance (Reference Material):**
{guidance}

### OUTPUT FORMAT
{format_instructions}
"""

def format_evidence(results: List[RuleResult]) -> str:
    if not results:
        return "No specific rules triggered."
    
    evidence_str = ""
    for r in results:
        evidence_str += f"- **{r.typology}** (Rule ID: {r.rule_id}, Confidence: {r.confidence})\n"
        for e in r.evidence:
            evidence_str += f"  - {e.field}: {e.value} ({e.context or ''})\n"
    return evidence_str

def generate_sar(kyc: Dict, transactions: List[Dict], rule_results: List[RuleResult], guidance: str, llm=None) -> Dict:
    """
    Generates the SAR narrative using an LLM with structured output.
    """
    parser = JsonOutputParser(pydantic_object=SARStructuredOutput)
    
    prompt = PromptTemplate(
        template=SAR_PROMPT_TEMPLATE,
        input_variables=["kyc_data", "evidence_context", "transaction_summary", "guidance"],
        partial_variables={"format_instructions": parser.get_format_instructions()}
    )
    
    evidence_text = format_evidence(rule_results)
    
    # Simple summary for prompt context
    tx_summary = f"Total Transactions: {len(transactions)}\nSample: {transactions[:5]}"

    if llm:
        # Force strict token limit at runtime to prevent 402 errors (LangChain override)
        llm_with_limit = llm.bind(max_tokens=1000)
        chain = prompt | llm_with_limit | parser
        try:
            return chain.invoke({
                "kyc_data": str(kyc),
                "evidence_context": evidence_text,
                "transaction_summary": tx_summary,
                "guidance": guidance
            })
        except Exception as e:
            return {
                "narrative": f"Error generating narrative: {e}",
                "rationale": "LLM Generation Failed.",
                "citations_used": [],
                "risk_summary": "Generation Error",
                "compliance_checklist": []
            }
    else:
        # Mock response for testing without API Key
        return {
            "narrative": "MOCK NARRATIVE: The customer CUST-123 participated in suspicious activity...",
            "rationale": "MOCK RATIONALE: Detected structuring patterns.",
            "citations_used": ["FIN-2012-G003"],
            "risk_summary": "Mock Risk: Structuring Detected",
            "compliance_checklist": ["Customer ID Verified", "Suspicious Activity Described"]
        }
