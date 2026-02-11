import pandas as pd
import numpy as np
from typing import List, Dict, Any

class BehaviorEngine:
    def __init__(self, historical_transactions: List[Dict[str, Any]]):
        self.history_df = pd.DataFrame(historical_transactions)

    def calculate_customer_baseline(self, customer_id: str) -> Dict[str, float]:
        """Calculates mean/stddev for transaction amounts."""
        if self.history_df.empty:
            return {"mean": 0.0, "std": 0.0}

        cust_txs = self.history_df[self.history_df['customer_id'] == customer_id]
        if cust_txs.empty:
            return {"mean": 0.0, "std": 0.0}
            
        return {
            "mean": cust_txs['amount'].mean(),
            "std": cust_txs['amount'].std()
        }

    def detect_anomalies(self, current_transactions: List[Dict[str, Any]], z_score_threshold: float = 3.0) -> List[Dict[str, Any]]:
        """Detects transactions that deviate significantly from baseline."""
        anomalies = []
        if self.history_df.empty:
            return anomalies
            
        # For simplicity in this demo, we assume history_df includes the current batch 
        # or we baseline off the whole set. In production, history is separate.
        # Let's calculate baseline per customer in the current batch for now.
        
        current_df = pd.DataFrame(current_transactions)
        
        for cust_id in current_df['customer_id'].unique():
            baseline = self.calculate_customer_baseline(cust_id)
            if baseline['std'] == 0:
                continue
                
            cust_txs = current_df[current_df['customer_id'] == cust_id]
            
            for index, row in cust_txs.iterrows():
                z_score = (row['amount'] - baseline['mean']) / baseline['std']
                
                if abs(z_score) > z_score_threshold:
                    anomalies.append({
                        "transaction_id": row.get('transaction_id', 'unknown'),
                        "amount": row['amount'],
                        "z_score": round(z_score, 2),
                        "baseline_mean": round(baseline['mean'], 2)
                    })
                    
        return anomalies
