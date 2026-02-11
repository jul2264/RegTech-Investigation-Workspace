import sys
import os
import pandas as pd
from datetime import datetime, timedelta
sys.path.append(os.getcwd())

from src.models import CustomerKYC
from src.rules.structuring import StructuringRule

def debug_with_logging():
    with open("debug_log.txt", "w") as f:
        f.write("DEBUG: Starting Debug Script\n")
        try:
            kyc = CustomerKYC(customer_id="ADV-001", risk_rating="Low", occupation="Teacher")
            
            txs = []
            base_date = datetime.now()
            for i in range(10):
                txs.append({
                    "transaction_id": f"TX-PROX-{i}",
                    "amount": 9900.00,
                    "timestamp": (base_date + timedelta(days=i)).isoformat(),
                    "type": "deposit",
                    "memo": "Savings",
                    "date": (base_date + timedelta(days=i)).isoformat()
                })
                
            f.write(f"DEBUG: Created {len(txs)} transactions\n")
            
            # Create Rule
            f.write("DEBUG: Instantiating StructuringRule\n")
            rule = StructuringRule()
            
            f.write("DEBUG: Evaluating Rule\n")
            hits = rule.evaluate(txs, kyc)
            
            f.write(f"DEBUG: Hits found: {len(hits)}\n")
            for h in hits:
                f.write(f" - {h.typology}\n")
                
        except Exception as e:
            f.write(f"DEBUG: CRITICAL ERROR: {e}\n")
            import traceback
            traceback.print_exc(file=f)

if __name__ == "__main__":
    debug_with_logging()
