"""
Net Worth Page — Record asset/liability snapshots and track net worth over time.
"""
import streamlit as st
import pandas as pd
from datetime import date
from utils.sheets import get_all_records, append_row
from utils.charts import net_worth_line, assets_liabilities_bar

st.set_page_config(page_title="Net Worth", page_icon="🏦", layout="wide")
st.title("🏦 Net Worth Tracker")
st.caption("Record periodic snapshots of your assets and liabilities.")
st.divider()

# ── Input Form ────────────────────────────────────────────────────────────────
st.subheader("➕ Add Net Worth Snapshot")

# Pull current portfolio value to pre-fill
inv_df = get_all_records("investments")
if not inv_df.empty and "total" in inv_df.columns and "action" in inv_df.columns:
    inv_df["total"] = pd.to_numeric(inv_df["total"], errors="coerce").fillna(0)
    portfolio_val = inv_df[inv_df["action"] == "Buy"]["total"].sum() - \
                    inv_df[inv_df["action"] == "Sell"]["total"].sum()
else:
    portfolio_val = 0.0

with st.form("add_snapshot", clear_on_submit=True):
    snap_date = st.date_input("Snapshot Date", value=date.today())

    st.markdown("#### 🏦 Assets")
    a1, a2 = st.columns(2)
    with a1:
        cash         = st.number_input("Cash & Bank Accounts ($)", min_value=0.0, step=100.0, format="%.2f")
        investments  = st.number_input("Investments ($)", min_value=0.0, step=100.0, format="%.2f",
                                       value=round(portfolio_val, 2),
                                       help="Pre-filled from your investments log")
    with a2:
        real_estate  = st.number_input("Real Estate ($)", min_value=0.0, step=1000.0, format="%.2f")
        other_assets = st.number_input("Other Assets ($)", min_value=0.0, step=100.0, format="%.2f",
                                       help="Car value, collectibles, etc.")

    total_assets = cash + investments + real_estate + other_assets
    st.info(f"**Total Assets: ${total_assets:,.2f}**")

    st.markdown("#### 💳 Liabilities")
    l1, l2 = st.columns(2)
    with l1:
        mortgage     = st.number_input("Mortgage Balance ($)", min_value=0.0, step=1000.0, format="%.2f")
        car_loan     = st.number_input("Car Loan ($)", min_value=0.0, step=100.0, format="%.2f")
    with l2:
        credit_cards = st.number_input("Credit Card Debt ($)", min_value=0.0, step=100.0, format="%.2f")
        other_debt   = st.number_input("Other Debt ($)", min_value=0.0, step=100.0, format="%.2f")

    total_liabilities = mortgage + car_loan + credit_cards + other_debt
    net_worth_val     = total_assets - total_liabilities

    col_a, col_b, col_c = st.columns(3)
    col_a.metric("Total Assets",      f"${total_assets:,.2f}")
    col_b.metric("Total Liabilities", f"${total_liabilities:,.2f}")
    col_c.metric("Net Worth",         f"${net_worth_val:,.2f}",
                 delta_color="normal" if net_worth_val >= 0 else "inverse")

    submitted = st.form_submit_button("💾 Save Snapshot", use_container_width=True)

    if submitted:
        append_row("net_worth", [
            str(snap_date), cash, investments, real_estate, other_assets,
            mortgage, car_loan, credit_cards, other_debt, round(net_worth_val, 2)
        ])
        st.success(f"✅ Net worth snapshot of ${net_worth_val:,.2f} saved for {snap_date}!")

st.divider()

# ── History ───────────────────────────────────────────────────────────────────
df = get_all_records("net_worth")

if df.empty:
    st.info("No snapshots yet. Add your first one above!")
else:
    numeric_cols = ["cash", "investments", "real_estate", "other_assets",
                    "mortgage", "car_loan", "credit_cards", "other_debt", "net_worth"]
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.sort_values("date")

    # Latest snapshot metrics
    latest = df.iloc[-1]
    prev   = df.iloc[-2] if len(df) > 1 else None

    c1, c2, c3 = st.columns(3)
    nw_delta = float(latest["net_worth"] - prev["net_worth"]) if prev is not None else None
    c1.metric("Latest Net Worth",
              f"${latest['net_worth']:,.0f}",
              delta=f"${nw_delta:+,.0f}" if nw_delta is not None else None)
    total_assets_latest = sum(float(latest.get(c, 0)) for c in ["cash", "investments", "real_estate", "other_assets"])
    total_liab_latest   = sum(float(latest.get(c, 0)) for c in ["mortgage", "car_loan", "credit_cards", "other_debt"])
    c2.metric("Total Assets",      f"${total_assets_latest:,.0f}")
    c3.metric("Total Liabilities", f"${total_liab_latest:,.0f}")

    st.divider()

    # Charts
    col_left, col_right = st.columns(2)
    with col_left:
        st.plotly_chart(net_worth_line(df), use_container_width=True)
    with col_right:
        st.plotly_chart(assets_liabilities_bar(df), use_container_width=True)

    st.divider()

    # Snapshot history table
    st.subheader("📋 Snapshot History")
    display = df.sort_values("date", ascending=False).copy()
    display["date"] = display["date"].dt.strftime("%Y-%m-%d")
    for col in numeric_cols:
        if col in display.columns:
            display[col] = display[col].apply(lambda x: f"${x:,.2f}")
    st.dataframe(display, use_container_width=True, hide_index=True)
