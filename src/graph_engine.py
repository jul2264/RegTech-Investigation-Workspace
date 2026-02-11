import networkx as nx
import pandas as pd
from typing import List, Dict, Any

class GraphEngine:
    def __init__(self, transactions: List[Dict[str, Any]]):
        self.transactions = transactions
        self.graph = self._build_graph()

    def _build_graph(self) -> nx.DiGraph:
        """Builds a directed graph from transactions."""
        G = nx.DiGraph()
        for tx in self.transactions:
            sender = tx.get('sender')
            recipient = tx.get('recipient')
            amount = tx.get('amount', 0)
            
            if sender and recipient:
                # Add edge with weight = amount
                # If edge exists, add to weight (simplified for now)
                if G.has_edge(sender, recipient):
                    G[sender][recipient]['weight'] += amount
                    G[sender][recipient]['count'] += 1
                else:
                    G.add_edge(sender, recipient, weight=amount, count=1)
        return G

    def detect_cycles(self) -> List[List[str]]:
        """Detects circular transaction loops (e.g., A -> B -> C -> A)."""
        try:
            cycles = list(nx.simple_cycles(self.graph))
            # Filter for meaningful cycles (e.g., length > 2) if needed
            return [c for c in cycles if len(c) > 2]
        except:
            return []

    def detect_fan_out(self, threshold: int = 3) -> List[str]:
        """Detects nodes sending funds to many distinct recipients (Fan-Out)."""
        fan_out_nodes = []
        for node in self.graph.nodes():
            if self.graph.out_degree(node) >= threshold:
                fan_out_nodes.append(node)
        return fan_out_nodes

    def detect_fan_in(self, threshold: int = 3) -> List[str]:
         """Detects nodes receiving funds from many distinct senders (Fan-In/Funnel)."""
         fan_in_nodes = []
         for node in self.graph.nodes():
             if self.graph.in_degree(node) >= threshold:
                 fan_in_nodes.append(node)
         return fan_in_nodes

    def get_network_stats(self) -> Dict[str, Any]:
        return {
            "node_count": self.graph.number_of_nodes(),
            "edge_count": self.graph.number_of_edges(),
            "density": nx.density(self.graph)
        }
