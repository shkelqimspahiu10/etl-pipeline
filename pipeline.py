import pandas as pd
from sqlalchemy import create_engine, text
from datetime import datetime
import os

DB_PATH = "pipeline.db"
LOG_PATH = "pipeline_log.csv"

def get_engine():
    return create_engine(f"sqlite:///{DB_PATH}")

def log(message, status="SUCCESS"):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    entry = {"timestamp": timestamp, "message": message, "status": status}
    print(f"[{timestamp}] [{status}] {message}")

    if os.path.exists(LOG_PATH):
        log_df = pd.read_csv(LOG_PATH)
    else:
        log_df = pd.DataFrame(columns=["timestamp", "message", "status"])

    log_df = pd.concat([log_df, pd.DataFrame([entry])], ignore_index=True)
    log_df.to_csv(LOG_PATH, index=False)

def extract():
    log("Extracting source files")
    orders = pd.read_csv("sources/orders.csv", parse_dates=["order_date"])
    customers = pd.read_csv("sources/customers.csv", parse_dates=["signup_date"])
    tickets = pd.read_csv("sources/tickets.csv", parse_dates=["created_at"])
    log(f"Extracted {len(orders)} orders, {len(customers)} customers, {len(tickets)} tickets")
    return orders, customers, tickets

def transform(orders, customers, tickets):
    log("Transforming data")

    # Merge orders with customers
    enriched = orders.merge(customers, on="customer_id", how="left")

    # Add month column
    enriched["month"] = enriched["order_date"].dt.to_period("M").astype(str)

    # Calculate ticket counts per customer
    ticket_counts = tickets.groupby("customer_id").agg(
        total_tickets=("ticket_id", "count"),
        resolved_tickets=("resolved", "sum")
    ).reset_index()

    enriched = enriched.merge(ticket_counts, on="customer_id", how="left")
    enriched["total_tickets"] = enriched["total_tickets"].fillna(0).astype(int)
    enriched["resolved_tickets"] = enriched["resolved_tickets"].fillna(0).astype(int)

    # Monthly revenue summary
    monthly_revenue = enriched.groupby("month")["amount"].sum().reset_index()
    monthly_revenue.columns = ["month", "revenue"]

    # Customer summary
    customer_summary = enriched.groupby("customer_id").agg(
        total_orders=("order_id", "count"),
        total_revenue=("amount", "sum"),
        avg_order=("amount", "mean")
    ).reset_index()

    log(f"Transformed: {len(enriched)} enriched orders, {len(monthly_revenue)} months")
    return enriched, monthly_revenue, customer_summary

def load(enriched, monthly_revenue, customer_summary):
    log("Loading into database")
    engine = get_engine()

    with engine.begin() as conn:
        enriched.to_sql("orders_enriched", conn, if_exists="replace", index=False)
        monthly_revenue.to_sql("monthly_revenue", conn, if_exists="replace", index=False)
        customer_summary.to_sql("customer_summary", conn, if_exists="replace", index=False)

    log(f"Loaded 3 tables into {DB_PATH}")

def run_pipeline():
    log("=== PIPELINE START ===")
    try:
        orders, customers, tickets = extract()
        enriched, monthly_revenue, customer_summary = transform(orders, customers, tickets)
        load(enriched, monthly_revenue, customer_summary)
        log("=== PIPELINE COMPLETE ===")
    except Exception as e:
        log(f"Pipeline failed: {str(e)}", status="ERROR")
        raise

if __name__ == "__main__":
    run_pipeline()