"""
Budget Page — Log income/expenses and view monthly trends.
"""
import streamlit as st
import pandas as pd
from datetime import date
from utils.sheets import get_all_records, append_row
from utils.charts import monthly_bar, expense_donut

st.set_page_config(page_title="Budget", page_icon="💰", layout="wide")
st.title("💰 Budget Tracker")
st.caption("Registra tus ingresos y gastos, y analiza tus patrones de gasto.")
st.divider()

INCOME_CATEGORIES  = ["Salary", "Freelance", "Dividends", "Rental", "Bonus", "Other"]
EXPENSE_CATEGORIES = ["Housing", "Food & Dining", "Transport", "Health",
                      "Entertainment", "Utilities", "Education", "Shopping",
                      "Travel", "Insurance", "Other"]

# ── Input Form ────────────────────────────────────────────────────────────────
st.subheader("➕ Añadir Transacción")

with st.form("add_transaction", clear_on_submit=True):
    col1, col2 = st.columns(2)
    with col1:
        tx_date   = st.date_input("Fecha", value=date.today())
        tx_type   = st.selectbox("Tipo", ["Income", "Expense"])
    with col2:
        tx_amount = st.number_input("Importe (€)", min_value=0.01, step=0.01, format="%.2f")
        tx_desc   = st.text_input("Descripción", placeholder="ej. Nómina mensual, Compra supermercado…")

    if tx_type == "Income":
        tx_category = st.selectbox("Categoría", INCOME_CATEGORIES)
    else:
        tx_category = st.selectbox("Categoría", EXPENSE_CATEGORIES)

    submitted = st.form_submit_button("💾 Guardar Transacción", use_container_width=True)

    if submitted:
        if tx_amount <= 0:
            st.error("El importe debe ser mayor que 0.")
        else:
            append_row("transactions", [
                str(tx_date), tx_type, tx_category, tx_desc, tx_amount
            ])
            st.success(f"✅ {tx_type} de €{tx_amount:,.2f} guardado correctamente!")

st.divider()

# ── Load & display data ───────────────────────────────────────────────────────
df = get_all_records("transactions")

if df.empty:
    st.info("Sin transacciones todavía. ¡Añade la primera arriba!")
else:
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce").fillna(0)
    df["date"]   = pd.to_datetime(df["date"], errors="coerce")

    # Summary metrics
    total_income  = df[df["type"] == "Income"]["amount"].sum()
    total_expense = df[df["type"] == "Expense"]["amount"].sum()
    net           = total_income - total_expense

    c1, c2, c3 = st.columns(3)
    c1.metric("Total Ingresos (Histórico)",  f"€{total_income:,.0f}")
    c2.metric("Total Gastos (Histórico)",    f"€{total_expense:,.0f}")
    c3.metric("Saldo Neto",                  f"€{net:,.0f}", delta_color="normal" if net >= 0 else "inverse")

    st.divider()

    # Charts
    col_left, col_right = st.columns(2)
    with col_left:
        st.plotly_chart(monthly_bar(df), use_container_width=True)
    with col_right:
        st.plotly_chart(expense_donut(df), use_container_width=True)

    st.divider()

    # Recent transactions table
    st.subheader("📋 Últimas Transacciones")
    recent = df.sort_values("date", ascending=False).head(50).copy()
    recent["date"]   = recent["date"].dt.strftime("%Y-%m-%d")
    recent["amount"] = recent["amount"].apply(lambda x: f"€{x:,.2f}")

    def color_type(val):
        color = "#00C9A7" if val == "Income" else "#FF6B6B"
        return f"color: {color}; font-weight: bold"

    styled = recent[["date", "type", "category", "description", "amount"]].style.applymap(
        color_type, subset=["type"]
    )
    st.dataframe(styled, use_container_width=True, hide_index=True)
