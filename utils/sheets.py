"""
Data backend: Google Sheets (primary) with CSV fallback for local dev.
"""
import os
import pandas as pd
from pathlib import Path
import streamlit as st

DATA_DIR = Path(__file__).parent.parent / "data"
DATA_DIR.mkdir(exist_ok=True)

SHEET_SCHEMAS = {
    "transactions": ["date", "type", "category", "description", "amount"],
    "investments":  ["date", "asset_type", "ticker", "action", "quantity", "price", "total"],
    "net_worth":    ["date", "savings", "real_estate", "funds", "stocks",
                     "venture_capital", "crypto", "mortgage", "car_loan",
                     "credit_cards", "other_debt", "net_worth"],
}


def _use_sheets() -> bool:
    """Return True if Google Sheets credentials are available."""
    try:
        return "gcp_service_account" in st.secrets
    except Exception:
        return False


def _get_gspread_client():
    import gspread
    from google.oauth2.service_account import Credentials
    scopes = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive",
    ]
    creds = Credentials.from_service_account_info(
        dict(st.secrets["gcp_service_account"]), scopes=scopes
    )
    return gspread.authorize(creds)


def _get_spreadsheet_name() -> str:
    try:
        return st.secrets["sheets"]["spreadsheet_name"]
    except Exception:
        return "Personal Finance Dashboard"


# ── CSV helpers ──────────────────────────────────────────────────────────────

def _csv_path(sheet_name: str) -> Path:
    return DATA_DIR / f"{sheet_name}.csv"


def _read_csv(sheet_name: str) -> pd.DataFrame:
    path = _csv_path(sheet_name)
    if path.exists():
        return pd.read_csv(path)
    return pd.DataFrame(columns=SHEET_SCHEMAS.get(sheet_name, []))


def _append_csv(sheet_name: str, row: list):
    df = _read_csv(sheet_name)
    cols = SHEET_SCHEMAS.get(sheet_name, [f"col{i}" for i in range(len(row))])
    new_row = pd.DataFrame([dict(zip(cols, row))])
    df = pd.concat([df, new_row], ignore_index=True)
    df.to_csv(_csv_path(sheet_name), index=False)


# ── Google Sheets helpers ─────────────────────────────────────────────────────

def _ensure_worksheet(spreadsheet, sheet_name: str):
    """Get or create a worksheet, adding headers if new."""
    try:
        ws = spreadsheet.worksheet(sheet_name)
    except Exception:
        ws = spreadsheet.add_worksheet(title=sheet_name, rows=1000, cols=20)
        headers = SHEET_SCHEMAS.get(sheet_name, [])
        if headers:
            ws.append_row(headers)
    return ws


# ── Public API ────────────────────────────────────────────────────────────────

@st.cache_data(ttl=30)
def get_all_records(sheet_name: str) -> pd.DataFrame:
    """Fetch all rows from the given sheet/CSV as a DataFrame."""
    if _use_sheets():
        try:
            client = _get_gspread_client()
            spreadsheet = client.open(_get_spreadsheet_name())
            ws = _ensure_worksheet(spreadsheet, sheet_name)
            records = ws.get_all_records()
            return pd.DataFrame(records)
        except Exception as e:
            st.warning(f"Sheets read failed, using local CSV: {e}")
    return _read_csv(sheet_name)


def append_row(sheet_name: str, row: list):
    """Append a row to the given sheet/CSV and clear the cache."""
    if _use_sheets():
        try:
            client = _get_gspread_client()
            spreadsheet = client.open(_get_spreadsheet_name())
            ws = _ensure_worksheet(spreadsheet, sheet_name)
            ws.append_row(row)
            get_all_records.clear()
            return
        except Exception as e:
            st.warning(f"Sheets write failed, saving locally: {e}")
    _append_csv(sheet_name, row)
    get_all_records.clear()
