from typing import List
import pandas as pd
from datetime import timedelta
from src.rules.base_rule import BaseRule
from src.models import RuleResult, RuleEvidence, CustomerKYC
from src.registry import get_citation_for_rule

class StructuringRule(BaseRule):
    RULE_ID = "AML-STR-001"
    TYPOLOGY = "Structuring"
    
    def evaluate(self, transactions: List[dict], kyc: CustomerKYC) -> List[RuleResult]:
        initial_results = []
        df = pd.DataFrame(transactions)
        if df.empty:
            return []
            
        try:
            # Normalize columns
            if 'date' not in df.columns and 'timestamp' in df.columns:
                df['date'] = df['timestamp']
            if 'transaction_type' not in df.columns and 'type' in df.columns:
                df['transaction_type'] = df['type']

            df['date'] = pd.to_datetime(df['date'], utc=True).dt.tz_localize(None) # Force naive
            df = df.sort_values('date')
        except Exception as e:
            print(f"DEBUG: StructuringRule error: {e}")
            return []

        # Filter for cash deposits (normalized)
        # Handle both 'Cash Deposit' and 'deposit' for robustness
        cash_deposits = df[df['transaction_type'].isin(['Cash Deposit', 'deposit', 'cash_in'])]
        
        if cash_deposits.empty:
            return []
            
        # 1. Threshold Proximity Check ($9,000 - $10,000)
        proximity_txs = cash_deposits[(cash_deposits['amount'] >= 9000) & (cash_deposits['amount'] < 10000)]
        
        # 2. Sequential/Window Check (Smurfing detection)
        # We look for ANY cluster of deposits that sum > $10,000 within a short window (e.g., 7 days)
        # irrespective of individual amounts (to catch smaller amounts like $3,000 x 4)
        
        hits_found = False
        
        # Sliding window approach
        for i, row in cash_deposits.iterrows():
            if hits_found: break # Debounce
            
            window_start = row['date']
            window_end = row['date'] + timedelta(days=7) # Expanded window
            
            # Get all deposits in this window
            window_deposits = cash_deposits[
                (cash_deposits['date'] >= window_start) & 
                (cash_deposits['date'] <= window_end)
            ]
            
            total_amount = window_deposits['amount'].sum()
            tx_count = len(window_deposits)
            
            # Logic: 
            # - Total > $10k AND Count > 1 (Classic Structuring)
            # - OR High Frequency of Proximity Txs ($9k+) even if total < $10k (unlikely but possible attempt)
            
            if total_amount > 10000 and tx_count > 1:
                evidence = [
                    RuleEvidence(field="cash_deposits_count", value=str(tx_count), context=f"Window: {window_start.date()} to {window_end.date()}"),
                    RuleEvidence(field="total_amount", value="{:.2f}".format(total_amount), context="Exceeds $10,000 reporting threshold"),
                    RuleEvidence(field="pattern_type", value="Smurfing/Structuring", context=f"Multiple deposits ({tx_count}) avoiding CTR")
                ]
                
                # Check for noise dilution (if many small txs exist in dataset but we still found this cluster)
                # This logic inherently survives noise because we filter for 'cash_deposits' first.
                
                citation = get_citation_for_rule(self.RULE_ID)
                initial_results.append(RuleResult(
                    rule_id=self.RULE_ID,
                    typology=self.TYPOLOGY,
                    regulatory_id=citation['doc_id'] if citation else None,
                    confidence=0.95, 
                    evidence=evidence
                ))
                hits_found = True
        
        return initial_results
