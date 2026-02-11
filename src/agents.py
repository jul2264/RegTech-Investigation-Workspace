from typing import Dict, List
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from src.models import CustomerKYC, RuleResult

class AgenticCommittee:
    def __init__(self, llm=None):
        self.llm = llm

    def run_debate(self, kyc: CustomerKYC, transaction_summary: str, rule_hits: List[RuleResult]) -> Dict[str, str]:
        if not self.llm:
            return {
                "prosecutor": "AI Model not initialized.",
                "defense": "AI Model not initialized.",
                "judge": "Cannot render verdict."
            }

        # 1. Prosecutor Agent (Aggressive, risk-focused)
        prosecutor_prompt = ChatPromptTemplate.from_template("""
        You are a tough AML Prosecutor. Your job is to find EVERY reason why this customer is suspicious.
        Focus on:
        - Pattern severity (structuring, rapid movement)
        - Hidden risks involved
        - Why this looks like money laundering
        
        Customer: {kyc}
        Transactions: {summary}
        Rule Hits: {hits}
        
        Write a typically aggressive 3-bullet indictment.
        """)
        
        # 2. Defense Agent (Mitigating, business-focused)
        defense_prompt = ChatPromptTemplate.from_template("""
        You are a Defense Attorney for the customer. Your job is to find innocent explanations.
        Focus on:
        - Business legitimacy (occupation: {occupation})
        - Tenure (Customer since {opened})
        - Reasonable business practices for this sector
        
        Customer: {kyc}
        Transactions: {summary}
        Rule Hits: {hits}
        
        Write a 3-bullet defense theory explaining why this might be normal.
        """)
        
        # 3. Judge Agent (Neutral, synthesis)
        judge_prompt = ChatPromptTemplate.from_template("""
        You are a Neutral Compliance Judge. Weigh the arguments.
        
        PROSECUTION: {prosecution}
        
        DEFENSE: {defense}
        
        Render a verdict:
        1. Final Determination (Suspicious vs Reasonable)
        2. Key Deciding Factor
        """)

        # Execute Chain
        # Force strict token limit to prevent 402 errors
        llm_limited = self.llm.bind(max_tokens=600)
        
        chain_a = prosecutor_prompt | llm_limited
        chain_b = defense_prompt | llm_limited
        
        print("🕵️ Prosecutor arguing...")
        prosecution_arg = chain_a.invoke({
            "kyc": kyc.dict(), "summary": transaction_summary, "hits": str(rule_hits)
        }).content
        
        print("🛡️ Defense arguing...")
        defense_arg = chain_b.invoke({
            "kyc": kyc.dict(), "summary": transaction_summary, "hits": str(rule_hits), 
            "occupation": kyc.occupation, "opened": kyc.account_opened_date
        }).content
        
        chain_c = judge_prompt | llm_limited
        print("⚖️ Judge delimberating...")
        verdict = chain_c.invoke({
            "prosecution": prosecution_arg, "defense": defense_arg
        }).content
        
        return {
            "prosecutor": prosecution_arg,
            "defense": defense_arg,
            "judge": verdict
        }
