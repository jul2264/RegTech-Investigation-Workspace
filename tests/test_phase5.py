import sys
import os
import pandas as pd
sys.path.append(os.getcwd())

from src.graph_engine import GraphEngine
from src.behavior_engine import BehaviorEngine
from src.risk_engine import RiskEngine
from src.models import RuleResult

def test_graph_engine():
    print("Testing Graph Engine...")
    # Create a cycle: A -> B -> C -> A
    txs = [
        {"sender": "A", "recipient": "B", "amount": 100},
        {"sender": "B", "recipient": "C", "amount": 100},
        {"sender": "C", "recipient": "A", "amount": 100},
        {"sender": "A", "recipient": "D", "amount": 50}
    ]
    ge = GraphEngine(txs)
    cycles = ge.detect_cycles()
    print(f"Cycles detected: {cycles}")
    
    if any(set(c) == {'A', 'B', 'C'} for c in cycles):
        print("✅ Graph Cycle Detection Passed")
    else:
        print("❌ Graph Cycle Detection Failed")
        
    fan_out = ge.detect_fan_out(threshold=2)
    print(f"Fan-Out detected: {fan_out}")
    if "A" in fan_out:
        print("✅ Fan-Out Detection Passed")
    else:
        print("❌ Fan-Out Detection Failed")

def test_behavior_engine():
    print("\nTesting Behavior Engine...")
    # History: Customer X usually sends $100
    history = [
        {"customer_id": "X", "amount": 100},
        {"customer_id": "X", "amount": 100},
        {"customer_id": "X", "amount": 100},
        {"customer_id": "X", "amount": 100},
        {"customer_id": "X", "amount": 100},
    ]
    be = BehaviorEngine(history)
    
    # Current: Customer X sends $1000 (Anomaly)
    current = [{"customer_id": "X", "amount": 1000, "transaction_id": "TX-999"}]
    anomalies = be.detect_anomalies(current)
    print(f"Anomalies detected: {anomalies}")
    
    if len(anomalies) == 1 and anomalies[0]['transaction_id'] == "TX-999":
        print("✅ Behavior Anomaly Detection Passed")
    else:
        print("❌ Behavior Anomaly Detection Failed")

def test_risk_engine():
    print("\nTesting Risk Engine...")
    re = RiskEngine()
    
    hits = [RuleResult(rule_id="R1", typology="Structuring", confidence=0.9, evidence=[])]
    cycles = [["A", "B", "C"]]
    anomalies = [{"transaction_id": "TX-1", "z_score": 5.0}]
    
    score = re.calculate_risk_score(hits, cycles, anomalies)
    print(f"Calculated Risk Score: {score}")
    
    # Expected: (0.4 * 0.9) + (0.2 * 1) + (0.05 * 1) = 0.36 + 0.2 + 0.05 = 0.61 -> 61.0
    if 60.0 <= score <= 62.0:
        print("✅ Risk Scoring Passed")
    else:
        print(f"❌ Risk Scoring Failed (Expected ~61.0, got {score})")

if __name__ == "__main__":
    test_graph_engine()
    test_behavior_engine()
    test_risk_engine()
