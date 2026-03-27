"""
Investments Page — Track portfolio trades and holdings.
"""
import streamlit as st
import pandas as pd
from datetime import date
from utils.sheets import get_all_records, append_row
from utils.charts import portfolio_allocation, portfolio_value_line

st.set_page_config(page_title="Investments", page_icon="📈", layout="wide")
st.title("📈 Investment Portfolio")
st.caption("Log trades and track your portfolio value over time.")
st.divider()

ASSET_TYPES = ["Stock", "ETF", "Crypto", "Real Estate", "Bonds", "Cash/Savings", "Other"]
ACTIONS     = ["Buy", "Sell", "Dividend"]

# ── Input Form ────────────────────────────────────────────────────────────────
st.subheader("➕ Log a Trade")

with st.form("add_trade", clear_on_submit=True):
    col1, col2 = st.columns(2)
    with col1:
        trade_date   = st.date_input("Date", value=date.today())
        asset_type   = st.selectbox("Asset Type", ASSET_TYPES)
        action       = st.selectbox("Action", ACTIONS)
    with col2:
        ticker       = st.text_input("Asset Name / Ticker", placeholder="e.g. AAPL, BTC, S&P500 ETF")
        quantity     = st.number_input("Quantity / Units", min_value=0.0, step=0.001, format="%.4f")
        price        = st.number_input("Price per Unit ($)", min_value=0.0, step=0.01, format="%.2f")

    total = quantity * price
    st.info(f"💰 Total: **${total:,.2f}**")

    submitted = st.form_submit_button("💾 Save Trade", use_container_width=True)

    if submitted:
        if quantity <= 0 or price <= 0:
            st.error("Quantity and price must both be greater than 0.")
        elif not ticker.strip():
            st.error("Please enter an asset name or ticker.")
        else:
            append_row("investments", [
                str(trade_date), asset_type, ticker.strip().upper(),
                action, quantity, price, round(total, 2)
            ])
            st.success(f"✅ {action} of {quantity} × {ticker.upper()} @ ${price:,.2f} saved!")

st.divider()

# ── Load & display data ───────────────────────────────────────────────────────
df = get_all_records("investments")

if df.empty:
    st.info("No trades logged yet. Add your first one above!")
else:
    df["total"]    = pd.to_numeric(df["total"],    errors="coerce").fillna(0)
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce").fillna(0)
    df["price"]    = pd.to_numeric(df["price"],    errors="coerce").fillna(0)
    df["date"]     = pd.to_datetime(df["date"],    errors="coerce")

    # Portfolio summary
    buys  = df[df["action"] == "Buy"]
    sells = df[df["action"] == "Sell"]
    divs  = df[df["action"] == "Dividend"]

    total_invested  = buys["total"].sum()
    total_sold      = sells["total"].sum()
    total_dividends = divs["total"].sum()
    net_invested    = total_invested - total_sold

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Invested",   f"${total_invested:,.0f}")
    c2.metric("Total Sold",       f"${total_sold:,.0f}")
    c3.metric("Net Deployed",     f"${net_invested:,.0f}")
    c4.metric("Dividends Earned", f"${total_dividends:,.0f}")

    st.divider()

    # Charts
    col_left, col_right = st.columns(2)
    with col_left:
        st.plotly_chart(portfolio_allocation(df), use_container_width=True)
    with col_right:
        st.plotly_chart(portfolio_value_line(df), use_container_width=True)

    st.divider()

    # Holdings summary table
    st.subheader("📊 Holdings Summary")

    buys_grouped  = buys.groupby(["ticker", "asset_type"]).agg(
        qty_bought=("quantity", "sum"), invested=("total", "sum")
    ).reset_index()
    sells_grouped = sells.groupby("ticker").agg(
        qty_sold=("quantity", "sum"), proceeds=("total", "sum")
    ).reset_index()

    holdings = buys_grouped.merge(sells_grouped, on="ticker", how="left").fillna(0)
    holdings["net_qty"]  = holdings["qty_bought"] - holdings["qty_sold"]
    holdings["net_cost"] = holdings["invested"]   - holdings["proceeds"]
    holdings = holdings[holdings["net_qty"] > 0][
        ["ticker", "asset_type", "net_qty", "net_cost"]
    ].rename(columns={
        "ticker": "Asset", "asset_type": "Type",
        "net_qty": "Units Held", "net_cost": "Cost Basis ($)"
    })
    holdings["Cost Basis ($)"] = holdings["Cost Basis ($)"].apply(lambda x: f"${x:,.2f}")
    holdings["Units Held"]     = holdings["Units Held"].apply(lambda x: f"{x:,.4f}".rstrip("0").rstrip("."))

    st.dataframe(holdings, use_container_width=True, hide_index=True)

    st.divider()

    # Full trade log
    st.subheader("📋 Full Trade Log")
    log = df.sort_values("date", ascending=False).copy()
    log["date"]  = log["date"].dt.strftime("%Y-%m-%d")
    log["total"] = log["total"].apply(lambda x: f"${x:,.2f}")
    log["price"] = log["price"].apply(lambda x: f"${x:,.2f}")

    def color_action(val):
        colors = {"Buy": "#00C9A7", "Sell": "#FF6B6B", "Dividend": "#FFD166"}
        return f"color: {colors.get(val, '#FAFAFA')}; font-weight: bold"

    styled = log[["date", "action", "ticker", "asset_type", "quantity", "price", "total"]].style.applymap(
        color_action, subset=["action"]
    )
    st.dataframe(styled, use_container_width=True, hide_index=True)
