from typing import List, Dict, Any, NamedTuple
from src.models import RuleResult

class RiskBreakdown(NamedTuple):
    total_score: float
    components: Dict[str, float]

class RiskEngine:
    def __init__(self):
        # Configurable weights
        self.weights = {
            "Structuring": 0.4,
            "Rapid Movement": 0.3,
            "Graph_Cycle": 0.2,
            "Behavior_Anomaly": 0.1
        }
    
    def calculate_risk_score(self, rule_results: List[RuleResult], graph_anomalies: List[str], behavior_anomalies: List[Dict]) -> RiskBreakdown:
        score = 0.0
        components = {}
        
        # 1. Rule Scores
        rule_score = 0.0
        for res in rule_results:
            w = self.weights.get(res.typology, 0.1)
            # Add up weighted confidence
            contribution = w * res.confidence * 100
            rule_score += contribution
            components[res.typology] = round(contribution, 2)
            
        score += rule_score

        # 2. Graph Anomalies (Cycles)
        graph_score = 0.0
        if graph_anomalies:
            # Base 20 pts for cycle
            graph_score = 20.0 * len(graph_anomalies)
            components["Graph Network Risk"] = round(graph_score, 2)
        score += graph_score
            
        # 3. Behavioral Anomalies
        behavior_score = 0.0
        if behavior_anomalies:
            # 5 pts per anomaly, cap at 20
            behavior_score = min(len(behavior_anomalies) * 5.0, 20.0)
            components["Behavioral Logic"] = round(behavior_score, 2)
        score += behavior_score
            
        # 4. Critical Security Events (Prompt Injection)
        # Check rule results for Security/Injection typologies
        for res in rule_results:
            if res.typology == "Prompt Injection Attempt":
                score = 100.0 # Immediate max risk
                components["Security Alert"] = 100.0
            
        # Normalize to 0-100 scale
        final_score = min(round(score, 2), 100.0)
        
        return RiskBreakdown(total_score=final_score, components=components)
