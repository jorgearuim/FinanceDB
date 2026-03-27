"""
Investments Page — Track portfolio trades and holdings.
"""
import streamlit as st
import pandas as pd
from datetime import date
from utils.sheets import get_all_records, append_row
from utils.charts import portfolio_allocation, portfolio_value_line

st.set_page_config(page_title="Investments", page_icon="📈", layout="wide")
st.title("📈 Cartera de Inversiones")
st.caption("Registra operaciones y sigue el valor de tu cartera a lo largo del tiempo.")
st.divider()

ASSET_TYPES = ["Stock", "ETF", "Crypto", "Real Estate", "Bonds", "Cash/Savings", "Other"]
ACTIONS     = ["Buy", "Sell", "Dividend"]

# ── Input Form ────────────────────────────────────────────────────────────────
st.subheader("➕ Registrar Operación")

with st.form("add_trade", clear_on_submit=True):
    col1, col2 = st.columns(2)
    with col1:
        trade_date   = st.date_input("Fecha", value=date.today())
        asset_type   = st.selectbox("Tipo de Activo", ASSET_TYPES)
        action       = st.selectbox("Acción", ACTIONS)
    with col2:
        ticker       = st.text_input("Nombre / Ticker", placeholder="ej. AAPL, BTC, S&P500 ETF")
        quantity     = st.number_input("Cantidad / Unidades", min_value=0.0, step=0.001, format="%.4f")
        price        = st.number_input("Precio por Unidad (€)", min_value=0.0, step=0.01, format="%.2f")

    total = quantity * price
    st.info(f"💰 Total: **€{total:,.2f}**")

    submitted = st.form_submit_button("💾 Guardar Operación", use_container_width=True)

    if submitted:
        if quantity <= 0 or price <= 0:
            st.error("La cantidad y el precio deben ser mayores que 0.")
        elif not ticker.strip():
            st.error("Por favor introduce un nombre o ticker.")
        else:
            append_row("investments", [
                str(trade_date), asset_type, ticker.strip().upper(),
                action, quantity, price, round(total, 2)
            ])
            st.success(f"✅ {action} de {quantity} × {ticker.upper()} @ €{price:,.2f} guardado!")

st.divider()

# ── Load & display data ───────────────────────────────────────────────────────
df = get_all_records("investments")

if df.empty:
    st.info("Sin operaciones registradas. ¡Añade la primera arriba!")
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
    c1.metric("Total Invertido",   f"€{total_invested:,.0f}")
    c2.metric("Total Vendido",     f"€{total_sold:,.0f}")
    c3.metric("Capital Neto",      f"€{net_invested:,.0f}")
    c4.metric("Dividendos",        f"€{total_dividends:,.0f}")

    st.divider()

    # Charts
    col_left, col_right = st.columns(2)
    with col_left:
        st.plotly_chart(portfolio_allocation(df), use_container_width=True)
    with col_right:
        st.plotly_chart(portfolio_value_line(df), use_container_width=True)

    st.divider()

    # Holdings summary table
    st.subheader("📊 Resumen de Posiciones")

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
        "ticker": "Activo", "asset_type": "Tipo",
        "net_qty": "Unidades", "net_cost": "Coste Base (€)"
    })
    holdings["Coste Base (€)"] = holdings["Coste Base (€)"].apply(lambda x: f"€{x:,.2f}")
    holdings["Unidades"]       = holdings["Unidades"].apply(lambda x: f"{x:,.4f}".rstrip("0").rstrip("."))

    st.dataframe(holdings, use_container_width=True, hide_index=True)

    st.divider()

    # Full trade log
    st.subheader("📋 Historial de Operaciones")
    log = df.sort_values("date", ascending=False).copy()
    log["date"]  = log["date"].dt.strftime("%Y-%m-%d")
    log["total"] = log["total"].apply(lambda x: f"€{x:,.2f}")
    log["price"] = log["price"].apply(lambda x: f"€{x:,.2f}")

    def color_action(val):
        colors = {"Buy": "#00C9A7", "Sell": "#FF6B6B", "Dividend": "#FFD166"}
        return f"color: {colors.get(val, '#FAFAFA')}; font-weight: bold"

    styled = log[["date", "action", "ticker", "asset_type", "quantity", "price", "total"]].style.applymap(
        color_action, subset=["action"]
    )
    st.dataframe(styled, use_container_width=True, hide_index=True)
