"""
Net Worth Page — Record asset/liability snapshots and track net worth over time.
"""
import streamlit as st
import pandas as pd
from datetime import date
from utils.sheets import get_all_records, append_row
from utils.charts import net_worth_line, assets_liabilities_bar, net_worth_breakdown_area

st.set_page_config(page_title="Net Worth", page_icon="🏦", layout="wide")
st.title("🏦 Patrimonio Neto")
st.caption("Registra snapshots periódicos de tus activos y pasivos.")
st.divider()

# ── Input Form ────────────────────────────────────────────────────────────────
st.subheader("➕ Añadir Snapshot de Patrimonio")

with st.form("add_snapshot", clear_on_submit=True):
    snap_date = st.date_input("Fecha del Snapshot", value=date.today())

    st.markdown("#### 🏦 Activos")
    a1, a2, a3 = st.columns(3)
    with a1:
        savings       = st.number_input("Ahorro / Cuentas (€)",     min_value=0.0, step=100.0,  format="%.2f",
                                        help="Cuentas corrientes, cuentas de ahorro, depósitos")
        real_estate   = st.number_input("Inmuebles (€)",             min_value=0.0, step=1000.0, format="%.2f",
                                        help="Valor de mercado de propiedades")
    with a2:
        funds         = st.number_input("Fondos de Inversión (€)",   min_value=0.0, step=100.0,  format="%.2f",
                                        help="Fondos indexados, ETFs, fondos de gestión activa")
        stocks        = st.number_input("Acciones (€)",              min_value=0.0, step=100.0,  format="%.2f",
                                        help="Acciones individuales en cartera")
    with a3:
        venture_capital = st.number_input("Venture Capital (€)",     min_value=0.0, step=1000.0, format="%.2f",
                                          help="Inversiones en startups y capital riesgo")
        crypto        = st.number_input("Criptomonedas (€)",         min_value=0.0, step=100.0,  format="%.2f",
                                        help="BTC, ETH y otras criptomonedas")

    total_assets = savings + real_estate + funds + stocks + venture_capital + crypto
    st.info(f"**Total Activos: €{total_assets:,.2f}**")

    st.markdown("#### 💳 Pasivos")
    l1, l2 = st.columns(2)
    with l1:
        mortgage     = st.number_input("Hipoteca (€)",               min_value=0.0, step=1000.0, format="%.2f")
        car_loan     = st.number_input("Préstamo Coche (€)",         min_value=0.0, step=100.0,  format="%.2f")
    with l2:
        credit_cards = st.number_input("Deuda Tarjetas (€)",         min_value=0.0, step=100.0,  format="%.2f")
        other_debt   = st.number_input("Otras Deudas (€)",           min_value=0.0, step=100.0,  format="%.2f")

    total_liabilities = mortgage + car_loan + credit_cards + other_debt
    net_worth_val     = total_assets - total_liabilities

    col_a, col_b, col_c = st.columns(3)
    col_a.metric("Total Activos",  f"€{total_assets:,.2f}")
    col_b.metric("Total Pasivos",  f"€{total_liabilities:,.2f}")
    col_c.metric("Patrimonio Neto", f"€{net_worth_val:,.2f}",
                 delta_color="normal" if net_worth_val >= 0 else "inverse")

    submitted = st.form_submit_button("💾 Guardar Snapshot", use_container_width=True)

    if submitted:
        append_row("net_worth", [
            str(snap_date), savings, real_estate, funds, stocks,
            venture_capital, crypto, mortgage, car_loan,
            credit_cards, other_debt, round(net_worth_val, 2)
        ])
        st.success(f"✅ Patrimonio neto de €{net_worth_val:,.2f} guardado para {snap_date}!")

st.divider()

# ── History ───────────────────────────────────────────────────────────────────
df = get_all_records("net_worth")

if df.empty:
    st.info("Sin snapshots todavía. ¡Añade el primero arriba!")
else:
    asset_cols = ["savings", "real_estate", "funds", "stocks", "venture_capital", "crypto"]
    liab_cols  = ["mortgage", "car_loan", "credit_cards", "other_debt"]
    numeric_cols = asset_cols + liab_cols + ["net_worth"]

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
    c1.metric("Patrimonio Neto",
              f"€{latest['net_worth']:,.0f}",
              delta=f"€{nw_delta:+,.0f}" if nw_delta is not None else None)
    total_assets_latest = sum(float(latest.get(c, 0)) for c in asset_cols)
    total_liab_latest   = sum(float(latest.get(c, 0)) for c in liab_cols)
    c2.metric("Total Activos",  f"€{total_assets_latest:,.0f}")
    c3.metric("Total Pasivos",  f"€{total_liab_latest:,.0f}")

    st.divider()

    # Charts — row 1
    col_left, col_right = st.columns(2)
    with col_left:
        st.plotly_chart(net_worth_line(df), use_container_width=True)
    with col_right:
        st.plotly_chart(assets_liabilities_bar(df), use_container_width=True)

    # Charts — row 2: breakdown area chart
    st.plotly_chart(net_worth_breakdown_area(df), use_container_width=True)

    st.divider()

    # Snapshot history table
    st.subheader("📋 Historial de Snapshots")
    col_labels = {
        "date": "Fecha", "savings": "Ahorro", "real_estate": "Inmuebles",
        "funds": "Fondos", "stocks": "Acciones", "venture_capital": "Venture Capital",
        "crypto": "Cripto", "mortgage": "Hipoteca", "car_loan": "Préstamo Coche",
        "credit_cards": "Tarjetas", "other_debt": "Otras Deudas", "net_worth": "Patrimonio Neto",
    }
    display = df.sort_values("date", ascending=False).copy()
    display["date"] = display["date"].dt.strftime("%Y-%m-%d")
    for col in numeric_cols:
        if col in display.columns:
            display[col] = display[col].apply(lambda x: f"€{x:,.2f}")
    display = display.rename(columns=col_labels)
    st.dataframe(display, use_container_width=True, hide_index=True)
