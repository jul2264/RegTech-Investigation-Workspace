from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

class Address(BaseModel):
    street: str
    city: str
    state: str
    zip_code: str
    country: str = "USA"

class CustomerKYC(BaseModel):
    customer_id: str
    first_name: str
    middle_name: Optional[str] = None
    last_name: str
    date_of_birth: str
    occupation: str
    employer: Optional[str] = None
    annual_income: float
    risk_rating: str = Field(..., description="Low, Medium, High")
    address: Address
    account_opened_date: str

class Transaction(BaseModel):
    transaction_id: str
    customer_id: str
    date: str
    amount: float
    currency: str = "USD"
    sender: str
    recipient: str
    transaction_type: str = Field(..., description="Wire, ACH, Cash Deposit, etc.")
    memo: Optional[str] = None

class Alert(BaseModel):
    alert_id: str
    customer_id: str
    alert_date: str
    alert_type: str
    description: str
    related_transactions: List[str]
class ReviewAction(BaseModel):
    action: str = Field(..., description="Approve, Reject, escalate")
    comment: Optional[str] = None
    user_id: str
    timestamp: datetime = Field(default_factory=datetime.now)

class RuleEvidence(BaseModel):
    field: str
    value: str
    context: Optional[str] = None

class RuleResult(BaseModel):
    rule_id: str
    typology: str
    regulatory_id: Optional[str] = None
    confidence: float
    evidence: List[RuleEvidence]
