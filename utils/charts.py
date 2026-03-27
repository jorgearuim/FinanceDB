"""
Reusable Plotly chart factory functions — all dark-themed.
"""
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd

COLORS = {
    "teal":   "#00C9A7",
    "purple": "#6C63FF",
    "red":    "#FF6B6B",
    "yellow": "#FFD166",
    "blue":   "#118AB2",
    "bg":     "#0E1117",
    "card":   "#1A1D27",
    "text":   "#FAFAFA",
    "muted":  "#8B9BC1",
}

PALETTE = [COLORS["teal"], COLORS["purple"], COLORS["red"],
           COLORS["yellow"], COLORS["blue"], "#06D6A0", "#EF476F", "#FFB347"]

LAYOUT_BASE = dict(
    template="plotly_dark",
    paper_bgcolor=COLORS["card"],
    plot_bgcolor=COLORS["bg"],
    font=dict(color=COLORS["text"], family="sans-serif"),
    margin=dict(l=20, r=20, t=40, b=20),
)


def monthly_bar(df: pd.DataFrame) -> go.Figure:
    """Income vs Expenses grouped bar chart by month."""
    if df.empty:
        return _empty_fig("No transaction data yet")

    df = df.copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["month"] = df["date"].dt.to_period("M").astype(str)
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce").fillna(0)

    income = df[df["type"] == "Income"].groupby("month")["amount"].sum().reset_index(name="Income")
    expense = df[df["type"] == "Expense"].groupby("month")["amount"].sum().reset_index(name="Expense")
    merged = income.merge(expense, on="month", how="outer").fillna(0).sort_values("month")

    fig = go.Figure()
    fig.add_bar(x=merged["month"], y=merged["Income"],  name="Income",  marker_color=COLORS["teal"])
    fig.add_bar(x=merged["month"], y=merged["Expense"], name="Expenses", marker_color=COLORS["red"])
    fig.update_layout(**LAYOUT_BASE, title="Monthly Income vs Expenses", barmode="group")
    return fig


def expense_donut(df: pd.DataFrame) -> go.Figure:
    """Expense breakdown by category donut chart."""
    if df.empty:
        return _empty_fig("No expense data yet")

    df = df.copy()
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce").fillna(0)
    expenses = df[df["type"] == "Expense"]
    if expenses.empty:
        return _empty_fig("No expense data yet")

    by_cat = expenses.groupby("category")["amount"].sum().reset_index()
    fig = go.Figure(go.Pie(
        labels=by_cat["category"], values=by_cat["amount"],
        hole=0.55, marker_colors=PALETTE,
        textinfo="label+percent",
    ))
    fig.update_layout(**LAYOUT_BASE, title="Expense Breakdown by Category",
                      showlegend=True, legend=dict(orientation="v"))
    return fig


def portfolio_allocation(df: pd.DataFrame) -> go.Figure:
    """Asset allocation donut by asset type."""
    if df.empty:
        return _empty_fig("No investment data yet")

    df = df.copy()
    df["total"] = pd.to_numeric(df["total"], errors="coerce").fillna(0)
    buys = df[df["action"] == "Buy"].groupby("asset_type")["total"].sum().reset_index()
    sells = df[df["action"] == "Sell"].groupby("asset_type")["total"].sum().reset_index()
    merged = buys.merge(sells, on="asset_type", how="left", suffixes=("_buy", "_sell")).fillna(0)
    merged["net"] = merged["total_buy"] - merged["total_sell"]
    merged = merged[merged["net"] > 0]

    if merged.empty:
        return _empty_fig("No holdings yet")

    fig = go.Figure(go.Pie(
        labels=merged["asset_type"], values=merged["net"],
        hole=0.55, marker_colors=PALETTE, textinfo="label+percent",
    ))
    fig.update_layout(**LAYOUT_BASE, title="Portfolio Allocation")
    return fig


def net_worth_line(df: pd.DataFrame) -> go.Figure:
    """Net worth over time line chart."""
    if df.empty:
        return _empty_fig("No net worth data yet")

    df = df.copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["net_worth"] = pd.to_numeric(df["net_worth"], errors="coerce").fillna(0)
    df = df.sort_values("date")

    fig = go.Figure()
    fig.add_scatter(
        x=df["date"], y=df["net_worth"],
        mode="lines+markers",
        line=dict(color=COLORS["teal"], width=3),
        marker=dict(size=8, color=COLORS["teal"]),
        fill="tozeroy",
        fillcolor="rgba(0,201,167,0.12)",
        name="Net Worth",
    )
    fig.update_layout(**LAYOUT_BASE, title="Net Worth Over Time",
                      yaxis_tickprefix="$", yaxis_tickformat=",.0f")
    return fig


def assets_liabilities_bar(df: pd.DataFrame) -> go.Figure:
    """Stacked assets vs liabilities bar chart over time."""
    if df.empty:
        return _empty_fig("No net worth snapshots yet")

    df = df.copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    asset_cols = ["cash", "investments", "real_estate", "other_assets"]
    liability_cols = ["mortgage", "car_loan", "credit_cards", "other_debt"]

    for col in asset_cols + liability_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    df = df.sort_values("date")
    fig = go.Figure()

    asset_colors  = [COLORS["teal"], COLORS["blue"], COLORS["purple"], COLORS["yellow"]]
    liab_colors   = [COLORS["red"], "#FF9F43", "#EE5A24", "#C0392B"]

    for col, color in zip(asset_cols, asset_colors):
        if col in df.columns:
            fig.add_bar(x=df["date"], y=df[col], name=col.replace("_", " ").title(),
                        marker_color=color, offsetgroup="assets", base=0)

    for col, color in zip(liability_cols, liab_colors):
        if col in df.columns:
            fig.add_bar(x=df["date"], y=-df[col], name=col.replace("_", " ").title(),
                        marker_color=color, offsetgroup="liabs", base=0)

    fig.update_layout(**LAYOUT_BASE, title="Assets vs Liabilities",
                      barmode="stack", yaxis_tickprefix="$", yaxis_tickformat=",.0f")
    return fig


def portfolio_value_line(df: pd.DataFrame) -> go.Figure:
    """Cumulative portfolio invested value over time."""
    if df.empty:
        return _empty_fig("No investment data yet")

    df = df.copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["total"] = pd.to_numeric(df["total"], errors="coerce").fillna(0)
    df["signed"] = df.apply(lambda r: r["total"] if r["action"] == "Buy" else -r["total"], axis=1)
    daily = df.groupby("date")["signed"].sum().cumsum().reset_index(name="portfolio_value")

    fig = go.Figure()
    fig.add_scatter(
        x=daily["date"], y=daily["portfolio_value"],
        mode="lines+markers",
        line=dict(color=COLORS["purple"], width=3),
        marker=dict(size=7, color=COLORS["purple"]),
        fill="tozeroy", fillcolor="rgba(108,99,255,0.12)",
        name="Portfolio Value",
    )
    fig.update_layout(**LAYOUT_BASE, title="Portfolio Value Over Time",
                      yaxis_tickprefix="$", yaxis_tickformat=",.0f")
    return fig


def _empty_fig(msg: str) -> go.Figure:
    fig = go.Figure()
    fig.add_annotation(text=msg, x=0.5, y=0.5, xref="paper", yref="paper",
                       showarrow=False, font=dict(size=16, color=COLORS["muted"]))
    fig.update_layout(**LAYOUT_BASE)
    return fig
