"""Local Streamlit dashboard for the analytical warehouse."""
from __future__ import annotations

import os
import sqlite3

import pandas as pd


def load(query: str) -> pd.DataFrame:
    conn = sqlite3.connect(os.getenv("WAREHOUSE_PATH", "data/warehouse/customer360.db")); frame = pd.read_sql_query(query, conn); conn.close(); return frame

def main() -> None:
    import streamlit as st
    st.set_page_config(page_title="Customer 360", layout="wide"); st.title("E-Commerce Customer 360")
    kpis = load("select count(*) as customers, coalesce(sum(total_spend),0) as revenue, coalesce(sum(total_orders),0) as orders, coalesce(avg(average_order_value),0) as aov from customer_360")
    cols = st.columns(4)
    for col, (label, value) in zip(cols, [("Customers", kpis.iloc[0].customers), ("Revenue", f"${kpis.iloc[0].revenue:,.0f}"), ("Orders", kpis.iloc[0].orders), ("AOV", f"${kpis.iloc[0].aov:,.2f}")]): col.metric(label, value)
    st.subheader("Customer segments"); st.bar_chart(load("select segment, count(*) as customers, sum(total_spend) as revenue from customer_360 group by segment").set_index("segment"))
    st.subheader("Daily sales"); st.line_chart(load("select sales_date, revenue from daily_sales order by sales_date").set_index("sales_date"))
    st.subheader("Customer 360 sample"); st.dataframe(load("select * from customer_360 order by total_spend desc limit 100"), use_container_width=True)
if __name__ == "__main__": main()
