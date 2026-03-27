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
    "green":  "#06D6A0",
    "orange": "#FFB347",
    "pink":   "#EF476F",
    "cyan":   "#00B4D8",
    "lime":   "#90BE6D",
    "bg":     "#0E1117",
    "card":   "#1A1D27",
    "text":   "#FAFAFA",
    "muted":  "#8B9BC1",
}

PALETTE = [
    COLORS["teal"], COLORS["purple"], COLORS["blue"],
    COLORS["yellow"], COLORS["green"], COLORS["orange"],
    COLORS["pink"], COLORS["cyan"], COLORS["lime"],
]

# Asset category colors (savings, real_estate, funds, stocks, vc, crypto)
ASSET_COLORS = [
    "#00C9A7",  # savings — teal
    "#6C63FF",  # real_estate — purple
    "#118AB2",  # funds — blue
    "#FFD166",  # stocks — yellow
    "#06D6A0",  # venture_capital — green
    "#FFB347",  # crypto — orange
]

LIAB_COLORS = [COLORS["red"], "#FF9F43", "#EE5A24", "#C0392B"]

LAYOUT_BASE = dict(
    template="plotly_dark",
    paper_bgcolor=COLORS["card"],
    plot_bgcolor=COLORS["bg"],
    font=dict(color=COLORS["text"], family="sans-serif", size=13),
    margin=dict(l=20, r=20, t=50, b=30),
    hoverlabel=dict(bgcolor=COLORS["card"], bordercolor=COLORS["muted"], font_size=13),
)


def _euro(val) -> str:
    return f"€{val:,.0f}"


def monthly_bar(df: pd.DataFrame) -> go.Figure:
    """Income vs Expenses grouped bar chart by month."""
    if df.empty:
        return _empty_fig("Sin datos de transacciones")

    df = df.copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["month"] = df["date"].dt.to_period("M").astype(str)
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce").fillna(0)

    income = df[df["type"] == "Income"].groupby("month")["amount"].sum().reset_index(name="Income")
    expense = df[df["type"] == "Expense"].groupby("month")["amount"].sum().reset_index(name="Expense")
    merged = income.merge(expense, on="month", how="outer").fillna(0).sort_values("month")

    fig = go.Figure()
    fig.add_bar(
        x=merged["month"], y=merged["Income"], name="Ingresos",
        marker_color=COLORS["teal"],
        marker_line_color="rgba(0,201,167,0.3)", marker_line_width=1,
        hovertemplate="<b>%{x}</b><br>Ingresos: €%{y:,.0f}<extra></extra>",
    )
    fig.add_bar(
        x=merged["month"], y=merged["Expense"], name="Gastos",
        marker_color=COLORS["red"],
        marker_line_color="rgba(255,107,107,0.3)", marker_line_width=1,
        hovertemplate="<b>%{x}</b><br>Gastos: €%{y:,.0f}<extra></extra>",
    )
    fig.update_layout(
        **LAYOUT_BASE,
        title=dict(text="Ingresos vs Gastos Mensuales", font=dict(size=16)),
        barmode="group",
        yaxis=dict(tickprefix="€", tickformat=",.0f", gridcolor="rgba(139,155,193,0.15)"),
        xaxis=dict(gridcolor="rgba(139,155,193,0.1)"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    return fig


def expense_donut(df: pd.DataFrame) -> go.Figure:
    """Expense breakdown by category donut chart."""
    if df.empty:
        return _empty_fig("Sin datos de gastos")

    df = df.copy()
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce").fillna(0)
    expenses = df[df["type"] == "Expense"]
    if expenses.empty:
        return _empty_fig("Sin datos de gastos")

    by_cat = expenses.groupby("category")["amount"].sum().reset_index()
    fig = go.Figure(go.Pie(
        labels=by_cat["category"], values=by_cat["amount"],
        hole=0.6, marker_colors=PALETTE,
        textinfo="label+percent",
        textfont=dict(size=12),
        hovertemplate="<b>%{label}</b><br>€%{value:,.0f}<br>%{percent}<extra></extra>",
        pull=[0.03] * len(by_cat),
    ))
    total = by_cat["amount"].sum()
    fig.update_layout(
        **LAYOUT_BASE,
        title=dict(text="Desglose de Gastos por Categoría", font=dict(size=16)),
        showlegend=True,
        legend=dict(orientation="v", font=dict(size=11)),
        annotations=[dict(
            text=f"<b>€{total:,.0f}</b>",
            x=0.5, y=0.5, font=dict(size=18, color=COLORS["text"]),
            showarrow=False,
        )],
    )
    return fig


def portfolio_allocation(df: pd.DataFrame) -> go.Figure:
    """Asset allocation donut by asset type."""
    if df.empty:
        return _empty_fig("Sin datos de inversiones")

    df = df.copy()
    df["total"] = pd.to_numeric(df["total"], errors="coerce").fillna(0)
    buys = df[df["action"] == "Buy"].groupby("asset_type")["total"].sum().reset_index()
    sells = df[df["action"] == "Sell"].groupby("asset_type")["total"].sum().reset_index()
    merged = buys.merge(sells, on="asset_type", how="left", suffixes=("_buy", "_sell")).fillna(0)
    merged["net"] = merged["total_buy"] - merged["total_sell"]
    merged = merged[merged["net"] > 0]

    if merged.empty:
        return _empty_fig("Sin posiciones abiertas")

    total = merged["net"].sum()
    fig = go.Figure(go.Pie(
        labels=merged["asset_type"], values=merged["net"],
        hole=0.6, marker_colors=PALETTE,
        textinfo="label+percent",
        textfont=dict(size=12),
        hovertemplate="<b>%{label}</b><br>€%{value:,.0f}<br>%{percent}<extra></extra>",
        pull=[0.03] * len(merged),
    ))
    fig.update_layout(
        **LAYOUT_BASE,
        title=dict(text="Asignación de Cartera", font=dict(size=16)),
        annotations=[dict(
            text=f"<b>€{total:,.0f}</b>",
            x=0.5, y=0.5, font=dict(size=18, color=COLORS["text"]),
            showarrow=False,
        )],
    )
    return fig


def net_worth_line(df: pd.DataFrame) -> go.Figure:
    """Net worth over time line chart with improved styling."""
    if df.empty:
        return _empty_fig("Sin datos de patrimonio neto")

    df = df.copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["net_worth"] = pd.to_numeric(df["net_worth"], errors="coerce").fillna(0)
    df = df.sort_values("date")

    # Compute delta for hover
    df["delta"] = df["net_worth"].diff().fillna(0)

    fig = go.Figure()
    fig.add_scatter(
        x=df["date"], y=df["net_worth"],
        mode="lines+markers",
        line=dict(color=COLORS["teal"], width=3, shape="spline", smoothing=0.5),
        marker=dict(size=9, color=COLORS["teal"], line=dict(color=COLORS["card"], width=2)),
        fill="tozeroy",
        fillcolor="rgba(0,201,167,0.10)",
        name="Patrimonio Neto",
        hovertemplate=(
            "<b>%{x|%b %Y}</b><br>"
            "Patrimonio: <b>€%{y:,.0f}</b><br>"
            "Cambio: €%{customdata:+,.0f}<extra></extra>"
        ),
        customdata=df["delta"],
    )
    fig.update_layout(
        **LAYOUT_BASE,
        title=dict(text="Evolución del Patrimonio Neto", font=dict(size=16)),
        yaxis=dict(
            tickprefix="€", tickformat=",.0f",
            gridcolor="rgba(139,155,193,0.15)",
            zeroline=True, zerolinecolor=COLORS["muted"], zerolinewidth=1,
        ),
        xaxis=dict(gridcolor="rgba(139,155,193,0.1)"),
        hovermode="x unified",
    )
    return fig


def assets_liabilities_bar(df: pd.DataFrame) -> go.Figure:
    """Stacked assets vs liabilities bar chart over time — new asset categories."""
    if df.empty:
        return _empty_fig("Sin instantáneas de patrimonio")

    df = df.copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce")

    asset_cols = ["savings", "real_estate", "funds", "stocks", "venture_capital", "crypto"]
    asset_labels = ["Ahorro", "Inmuebles", "Fondos", "Acciones", "Venture Capital", "Cripto"]
    liability_cols = ["mortgage", "car_loan", "credit_cards", "other_debt"]
    liability_labels = ["Hipoteca", "Préstamo Coche", "Tarjetas", "Otras Deudas"]

    for col in asset_cols + liability_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    df = df.sort_values("date")
    fig = go.Figure()

    for col, label, color in zip(asset_cols, asset_labels, ASSET_COLORS):
        if col in df.columns:
            fig.add_bar(
                x=df["date"], y=df[col], name=label,
                marker_color=color,
                marker_line_color="rgba(255,255,255,0.05)", marker_line_width=1,
                offsetgroup="assets", base=0,
                hovertemplate=f"<b>{label}</b>: €%{{y:,.0f}}<extra></extra>",
            )

    for col, label, color in zip(liability_cols, liability_labels, LIAB_COLORS):
        if col in df.columns:
            fig.add_bar(
                x=df["date"], y=-df[col], name=label,
                marker_color=color,
                marker_line_color="rgba(255,255,255,0.05)", marker_line_width=1,
                offsetgroup="liabs", base=0,
                hovertemplate=f"<b>{label}</b>: €%{{y:,.0f}}<extra></extra>",
            )

    fig.update_layout(
        **LAYOUT_BASE,
        title=dict(text="Activos vs Pasivos", font=dict(size=16)),
        barmode="stack",
        yaxis=dict(
            tickprefix="€", tickformat=",.0f",
            gridcolor="rgba(139,155,193,0.15)",
            zeroline=True, zerolinecolor=COLORS["muted"], zerolinewidth=1.5,
        ),
        xaxis=dict(gridcolor="rgba(139,155,193,0.1)"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(size=11)),
        hovermode="x",
    )
    return fig


def net_worth_breakdown_area(df: pd.DataFrame) -> go.Figure:
    """Stacked area chart showing net worth components over time."""
    if df.empty:
        return _empty_fig("Sin datos de patrimonio")

    df = df.copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    asset_cols = ["savings", "real_estate", "funds", "stocks", "venture_capital", "crypto"]
    asset_labels = ["Ahorro", "Inmuebles", "Fondos", "Acciones", "Venture Capital", "Cripto"]

    for col in asset_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    df = df.sort_values("date")
    fig = go.Figure()

    for col, label, color in zip(asset_cols, asset_labels, ASSET_COLORS):
        if col in df.columns and df[col].sum() > 0:
            fig.add_scatter(
                x=df["date"], y=df[col],
                mode="lines",
                name=label,
                stackgroup="one",
                line=dict(width=0.5, color=color),
                fillcolor=color.replace("#", "rgba(") + ",0.7)" if color.startswith("#") else color,
                hovertemplate=f"<b>{label}</b>: €%{{y:,.0f}}<extra></extra>",
            )

    fig.update_layout(
        **LAYOUT_BASE,
        title=dict(text="Composición del Patrimonio", font=dict(size=16)),
        yaxis=dict(
            tickprefix="€", tickformat=",.0f",
            gridcolor="rgba(139,155,193,0.15)",
        ),
        xaxis=dict(gridcolor="rgba(139,155,193,0.1)"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(size=11)),
        hovermode="x unified",
    )
    return fig


def portfolio_value_line(df: pd.DataFrame) -> go.Figure:
    """Cumulative portfolio invested value over time."""
    if df.empty:
        return _empty_fig("Sin datos de inversiones")

    df = df.copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["total"] = pd.to_numeric(df["total"], errors="coerce").fillna(0)
    df["signed"] = df.apply(lambda r: r["total"] if r["action"] == "Buy" else -r["total"], axis=1)
    daily = df.groupby("date")["signed"].sum().cumsum().reset_index(name="portfolio_value")

    fig = go.Figure()
    fig.add_scatter(
        x=daily["date"], y=daily["portfolio_value"],
        mode="lines+markers",
        line=dict(color=COLORS["purple"], width=3, shape="spline", smoothing=0.5),
        marker=dict(size=8, color=COLORS["purple"], line=dict(color=COLORS["card"], width=2)),
        fill="tozeroy", fillcolor="rgba(108,99,255,0.10)",
        name="Valor Cartera",
        hovertemplate="<b>%{x|%b %Y}</b><br>Valor: <b>€%{y:,.0f}</b><extra></extra>",
    )
    fig.update_layout(
        **LAYOUT_BASE,
        title=dict(text="Evolución del Valor de Cartera", font=dict(size=16)),
        yaxis=dict(
            tickprefix="€", tickformat=",.0f",
            gridcolor="rgba(139,155,193,0.15)",
            zeroline=True, zerolinecolor=COLORS["muted"], zerolinewidth=1,
        ),
        xaxis=dict(gridcolor="rgba(139,155,193,0.1)"),
        hovermode="x unified",
    )
    return fig


def _empty_fig(msg: str) -> go.Figure:
    fig = go.Figure()
    fig.add_annotation(text=msg, x=0.5, y=0.5, xref="paper", yref="paper",
                       showarrow=False, font=dict(size=16, color=COLORS["muted"]))
    fig.update_layout(**LAYOUT_BASE)
    return fig
