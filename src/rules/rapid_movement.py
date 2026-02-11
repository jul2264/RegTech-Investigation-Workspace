from typing import List
import pandas as pd
from datetime import timedelta
from src.rules.base_rule import BaseRule
from src.models import RuleResult, RuleEvidence, CustomerKYC
from src.registry import get_citation_for_rule

class RapidMovementRule(BaseRule):
    RULE_ID = "AML-MOV-001"
    TYPOLOGY = "Rapid Movement of Funds"
    
    def evaluate(self, transactions: List[dict], kyc: CustomerKYC) -> List[RuleResult]:
        results = []
        df = pd.DataFrame(transactions)
        if df.empty:
            return []
            
        df['date'] = pd.to_datetime(df['date'])
        df = df.sort_values('date')
        
        threshold = 5000.0
        large_credits = df[(df['amount'] >= threshold) & (df['transaction_type'].isin(['Wire', 'ACH']))] # Assuming credits are incoming (simplified)
        # For this synthetic data, we don't strictly distinguish credit/debit columns, 
        # so we'll assume 'sender' != Customer means Credit, 'recipient' != Customer means Debit.
        # But 'sender'/'recipient' in synthetic data are names.
        # Let's use a simplified heuristic: 
        # We will check for any two large transactions close in time where one might be in and one out.
        # Since we don't have a direction column in the schema yet, we will upgrade the schema or logic later.
        # For now, let's look for PAIRS of large transactions within 24 hours.
        
        for i, tx1 in large_credits.iterrows():
            window_end = tx1['date'] + timedelta(hours=24)
            
            # Find other large transactions in window
            nearby_txs = df[
                (df['date'] > tx1['date']) & 
                (df['date'] <= window_end) & 
                (df['amount'] >= threshold)
            ]
            
            if not nearby_txs.empty:
                # In a real app, we'd check In vs Out. 
                # Here we assume potential rapid movement if large volume moves quickly.
                tx2 = nearby_txs.iloc[0]
                
                evidence = [
                    RuleEvidence(field="initial_transaction", value=str(tx1['amount']), context=f"Date: {tx1['date']}"),
                    RuleEvidence(field="subsequent_transaction", value=str(tx2['amount']), context=f"Date: {tx2['date']}"),
                    RuleEvidence(field="time_delta_hours", value=str((tx2['date'] - tx1['date']).total_seconds() / 3600))
                ]
                
                citation = get_citation_for_rule(self.RULE_ID)
                results.append(RuleResult(
                    rule_id=self.RULE_ID,
                    typology=self.TYPOLOGY,
                    regulatory_id=citation['doc_id'] if citation else None,
                    confidence=0.85,
                    evidence=evidence
                ))
                break # Avoid spamming alerts for the same chain

        return results
