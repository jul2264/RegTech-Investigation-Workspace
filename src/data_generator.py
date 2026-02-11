import random
import json
import csv
import os
from datetime import datetime, timedelta
from faker import Faker
from models import CustomerKYC, Address, Transaction, Alert

fake = Faker()

def generate_kyc(customer_id: str) -> CustomerKYC:
    return CustomerKYC(
        customer_id=customer_id,
        first_name=fake.first_name(),
        last_name=fake.last_name(),
        date_of_birth=fake.date_of_birth(minimum_age=18, maximum_age=90).isoformat(),
        occupation=fake.job(),
        employer=fake.company(),
        annual_income=round(random.uniform(30000, 150000), 2),
        risk_rating=random.choice(["Low", "Medium", "High"]),
        address=Address(
            street=fake.street_address(),
            city=fake.city(),
            state=fake.state_abbr(),
            zip_code=fake.zipcode(),
            country="USA"
        ),
        account_opened_date=fake.date_this_decade().isoformat()
    )

def generate_transactions(customer_id: str, num_transactions: int = 20) -> list[Transaction]:
    transactions = []
    base_date = datetime.now() - timedelta(days=30)
    for i in range(num_transactions):
        tx_date = base_date + timedelta(days=random.randint(0, 30))
        amount = round(random.uniform(10, 5000), 2)
        # Introduce some "structuring" patterns occasionally
        if random.random() < 0.1:
            amount = round(random.uniform(9000, 9900), 2)
        
        transactions.append(Transaction(
            transaction_id=fake.uuid4(),
            customer_id=customer_id,
            date=tx_date.isoformat(),
            amount=amount,
            sender=random.choice([fake.company(), "Self", fake.name()]),
            recipient=random.choice([fake.company(), "Self", fake.name()]),
            transaction_type=random.choice(["Wire", "ACH", "Cash Deposit", "Check"]),
            memo=fake.sentence(nb_words=3)
        ))
    return transactions

def main():
    customer_id = "CUST-12345"
    kyc_data = generate_kyc(customer_id)
    transactions = generate_transactions(customer_id, num_transactions=50)

    # Determine data directory relative to script
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    data_dir = os.path.join(project_root, 'data')
    
    # Ensure data directory exists
    os.makedirs(data_dir, exist_ok=True)

    # Save KYC data
    with open(os.path.join(data_dir, 'kyc.json'), 'w') as f:
        f.write(kyc_data.model_dump_json())

    # Save Transactions
    with open(os.path.join(data_dir, 'transactions.csv'), 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(Transaction.model_fields.keys())
        for tx in transactions:
            writer.writerow(tx.model_dump().values())
    
    print(f"Generated data for customer {customer_id}")

if __name__ == "__main__":
    main()
