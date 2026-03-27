"""
Personal Finance Dashboard — Home / Summary
"""
import streamlit as st
import pandas as pd
from datetime import date
from utils.sheets import get_all_records
from utils.charts import net_worth_line

st.set_page_config(
    page_title="Finance Dashboard",
    page_icon="💎",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Header ────────────────────────────────────────────────────────────────────
st.title("💎 Personal Finance Dashboard")
st.caption(f"Last updated: {date.today().strftime('%B %d, %Y')}")
st.divider()

# ── Load data ─────────────────────────────────────────────────────────────────
tx_df  = get_all_records("transactions")
inv_df = get_all_records("investments")
nw_df  = get_all_records("net_worth")

# ── KPI calculations ──────────────────────────────────────────────────────────
today = pd.Timestamp.today()
month_start = today.replace(day=1)

def safe_numeric(df, col):
    if df.empty or col not in df.columns:
        return pd.Series(dtype=float)
    return pd.to_numeric(df[col], errors="coerce").fillna(0)

# Monthly income & expenses
if not tx_df.empty and "date" in tx_df.columns:
    tx_df["date"] = pd.to_datetime(tx_df["date"], errors="coerce")
    this_month = tx_df[tx_df["date"] >= month_start]
    this_month_num = this_month.copy()
    this_month_num["amount"] = safe_numeric(this_month, "amount")
    monthly_income  = this_month_num[this_month_num["type"] == "Income"]["amount"].sum()
    monthly_expense = this_month_num[this_month_num["type"] == "Expense"]["amount"].sum()
    net_savings     = monthly_income - monthly_expense
else:
    monthly_income = monthly_expense = net_savings = 0.0

# Portfolio value
if not inv_df.empty and "total" in inv_df.columns and "action" in inv_df.columns:
    inv_df["total"] = safe_numeric(inv_df, "total")
    buys  = inv_df[inv_df["action"] == "Buy"]["total"].sum()
    sells = inv_df[inv_df["action"] == "Sell"]["total"].sum()
    portfolio_value = buys - sells
else:
    portfolio_value = 0.0

# Latest net worth
if not nw_df.empty and "net_worth" in nw_df.columns:
    nw_df["net_worth"] = safe_numeric(nw_df, "net_worth")
    latest_nw = nw_df["net_worth"].iloc[-1] if len(nw_df) else 0.0
else:
    latest_nw = 0.0

# ── KPI Cards ─────────────────────────────────────────────────────────────────
col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "💰 Monthly Income",
    f"${monthly_income:,.0f}",
    help="Total income recorded this calendar month",
)
col2.metric(
    "💸 Monthly Expenses",
    f"${monthly_expense:,.0f}",
    delta=f"-${monthly_expense:,.0f}" if monthly_expense else None,
    delta_color="inverse",
    help="Total expenses recorded this calendar month",
)
col3.metric(
    "🏦 Net Savings",
    f"${net_savings:,.0f}",
    delta=f"{'▲' if net_savings >= 0 else '▼'} {abs(net_savings/monthly_income*100):.1f}% of income" if monthly_income else None,
    delta_color="normal" if net_savings >= 0 else "inverse",
)
col4.metric(
    "📈 Portfolio Value",
    f"${portfolio_value:,.0f}",
    help="Net invested (buys minus sells)",
)

st.divider()

# ── Net Worth Chart ────────────────────────────────────────────────────────────
st.subheader("Net Worth Over Time")
st.plotly_chart(net_worth_line(nw_df), use_container_width=True)

# ── Quick tips ────────────────────────────────────────────────────────────────
with st.expander("🚀 Getting started"):
    st.markdown("""
    **Navigate using the sidebar:**
    - **💰 Budget** — Log income and expenses, view monthly trends
    - **📈 Investments** — Track your portfolio (stocks, ETFs, crypto, etc.)
    - **🏦 Net Worth** — Record snapshots of your assets and liabilities

    **Data storage:**
    - Without Google Sheets credentials, data is saved locally to `data/*.csv`
    - To enable cloud sync, add your GCP service account to `.streamlit/secrets.toml`
    - See `README.md` for the full setup guide
    """)
