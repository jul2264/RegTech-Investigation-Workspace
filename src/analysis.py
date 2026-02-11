import pandas as pd
from typing import List, Dict
from datetime import datetime, timedelta

def detect_structuring(transactions: List[Dict], threshold: float = 10000.0, window_days: int = 3) -> List[str]:
    """
    Detects potential structuring: multiple cash deposits just below the reporting threshold.
    """
    flags = []
    df = pd.DataFrame(transactions)
    df['date'] = pd.to_datetime(df['date'])
    df = df.sort_values('date')

    # Filter for cash deposits
    cash_deposits = df[df['transaction_type'] == 'Cash Deposit']
    
    for i, row in cash_deposits.iterrows():
        if 9000 <= row['amount'] < threshold:
            # Check for other deposits in the window
            window_start = row['date']
            window_end = row['date'] + timedelta(days=window_days)
            recent_deposits = cash_deposits[(cash_deposits['date'] >= window_start) & (cash_deposits['date'] <= window_end)]
            
            if len(recent_deposits) > 1:
                flags.append(f"Potential Structuring: {len(recent_deposits)} deposits totaling ${recent_deposits['amount'].sum()} between {window_start.date()} and {window_end.date()}")

    return list(set(flags)) # Deduplicate

def detect_rapid_movement(transactions: List[Dict], threshold: float = 5000.0) -> List[str]:
    """
    Detects rapid movement of funds: large incoming followed by large outgoing.
    """
    flags = []
    df = pd.DataFrame(transactions)
    df['date'] = pd.to_datetime(df['date'])
    df = df.sort_values('date')

    # Simplified logic: look for large credits and debits within 24 hours
    # In a real system, you'd match specific amounts or patterns
    
    large_credits = df[df['amount'] >= threshold]
    large_debits = df[df['amount'] >= threshold]

    for i, credit in large_credits.iterrows():
        # Look for debits within 24 hours
        time_window = credit['date'] + timedelta(hours=24)
        matching_debits = large_debits[(large_debits['date'] > credit['date']) & (large_debits['date'] <= time_window)]
        
        if not matching_debits.empty:
            flags.append(f"Rapid Movement: Large credit of ${credit['amount']} followed by debit(s) within 24 hours.")

    return list(set(flags))

def get_regulatory_guidance(flag_type: str) -> str:
    """
    Mock RAG retriever. In a real system, this would query a Vector DB.
    """
    guidelines = {
        "Structuring": "FinCEN Guidance FIN-2012-G003: Structuring involves breaking down cash transactions to evade the $10,000 reporting threshold.",
        "Rapid Movement": "FATF Red Flag: Rapid movement of funds through accounts with no apparent economic or business purpose."
    }
    return guidelines.get(flag_type, "General AML guidance applies.")
