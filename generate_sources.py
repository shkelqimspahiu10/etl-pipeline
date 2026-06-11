import pandas as pd
import random
from faker import Faker
from datetime import datetime, timedelta
import os

fake = Faker()
random.seed(42)

os.makedirs("sources", exist_ok=True)

def random_date(start, end):
    return start + timedelta(days=random.randint(0, (end - start).days))

# Source 1 — Orders
orders = []
for i in range(1, 501):
    orders.append({
        "order_id": i,
        "customer_id": random.randint(1, 100),
        "product": random.choice(["Basic Plan", "Pro Plan", "Enterprise Plan"]),
        "amount": random.choice([29, 79, 199]),
        "order_date": random_date(datetime(2024, 1, 1), datetime(2025, 1, 1))
    })
pd.DataFrame(orders).to_csv("sources/orders.csv", index=False)

# Source 2 — Customers
customers = []
for i in range(1, 101):
    customers.append({
        "customer_id": i,
        "name": fake.name(),
        "email": fake.email(),
        "country": random.choice(["US", "DE", "FR", "GB", "IT"]),
        "signup_date": random_date(datetime(2023, 1, 1), datetime(2024, 1, 1))
    })
pd.DataFrame(customers).to_csv("sources/customers.csv", index=False)

# Source 3 — Support tickets
tickets = []
for i in range(1, 201):
    tickets.append({
        "ticket_id": i,
        "customer_id": random.randint(1, 100),
        "issue_type": random.choice(["billing", "technical", "account", "refund"]),
        "resolved": random.choice([True, False]),
        "created_at": random_date(datetime(2024, 1, 1), datetime(2025, 1, 1))
    })
pd.DataFrame(tickets).to_csv("sources/tickets.csv", index=False)

print("Sources generated: orders.csv, customers.csv, tickets.csv")