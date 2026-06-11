import streamlit as st
import pandas as pd
import plotly.express as px
from sqlalchemy import create_engine
from pipeline import run_pipeline
import os

st.set_page_config(page_title="ETL Pipeline Dashboard", layout="wide")
st.title("ETL Pipeline Dashboard")

DB_PATH = "pipeline.db"
LOG_PATH = "pipeline_log.csv"

def get_engine():
    return create_engine(f"sqlite:///{DB_PATH}")

# --- Run Pipeline Button ---
st.header("Pipeline Control")
if st.button("Run Pipeline Now"):
    with st.spinner("Running pipeline..."):
        run_pipeline()
    st.success("Pipeline completed successfully.")
    st.rerun()

# --- Pipeline Log ---
st.header("Pipeline Log")
if os.path.exists(LOG_PATH):
    log_df = pd.read_csv(LOG_PATH)
    st.dataframe(log_df.tail(20).iloc[::-1], use_container_width=True)
else:
    st.info("No pipeline runs yet.")

if not os.path.exists(DB_PATH):
    st.warning("No data yet. Run the pipeline first.")
    st.stop()

engine = get_engine()

# --- Monthly Revenue ---
st.header("Monthly Revenue")
monthly = pd.read_sql("SELECT * FROM monthly_revenue", engine)
fig1 = px.bar(monthly, x="month", y="revenue",
              title="Monthly Revenue",
              labels={"revenue": "Revenue ($)", "month": "Month"})
st.plotly_chart(fig1, use_container_width=True)

# --- Customer Summary ---
st.header("Customer Summary")
customers = pd.read_sql("SELECT * FROM customer_summary ORDER BY total_revenue DESC LIMIT 20", engine)
fig2 = px.bar(customers, x="customer_id", y="total_revenue",
              title="Top 20 Customers by Revenue")
st.plotly_chart(fig2, use_container_width=True)

# --- Enriched Orders ---
st.header("Enriched Orders Table")
orders = pd.read_sql("SELECT * FROM orders_enriched LIMIT 100", engine)
st.dataframe(orders, use_container_width=True)

# --- Stats ---
st.header("Database Stats")
col1, col2, col3 = st.columns(3)
total_orders = pd.read_sql("SELECT COUNT(*) as n FROM orders_enriched", engine).iloc[0]["n"]
total_revenue = pd.read_sql("SELECT SUM(amount) as n FROM orders_enriched", engine).iloc[0]["n"]
total_customers = pd.read_sql("SELECT COUNT(DISTINCT customer_id) as n FROM orders_enriched", engine).iloc[0]["n"]
col1.metric("Total Orders", int(total_orders))
col2.metric("Total Revenue", f"${total_revenue:,.2f}")
col3.metric("Total Customers", int(total_customers))