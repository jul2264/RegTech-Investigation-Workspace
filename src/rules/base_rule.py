from abc import ABC, abstractmethod
from typing import List, Dict
from src.models import RuleResult, Transaction, CustomerKYC

class BaseRule(ABC):
    @abstractmethod
    def evaluate(self, transactions: List[dict], kyc: CustomerKYC) -> List[RuleResult]:
        pass
