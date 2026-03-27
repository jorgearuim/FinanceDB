# 💎 Personal Finance Dashboard

A dark, professional Streamlit dashboard for tracking your **budget**, **investments**, and **net worth** — with manual data entry forms and persistent storage via Google Sheets (or local CSV for development).

## Features

- **💰 Budget Tracker** — Log income and expenses by category; view monthly bar charts and expense donut breakdowns
- **📈 Investment Portfolio** — Track buy/sell/dividend trades; see allocation by asset type and portfolio value over time
- **🏦 Net Worth** — Record periodic snapshots of assets and liabilities; track your net worth trend over time
- **Dark professional UI** — Teal/purple palette, Plotly dark charts, clean KPI metrics
- **Google Sheets backend** — Your data lives in a Google Sheet you own; falls back to local CSV in dev mode

---

## Quick Start (Local)

```bash
# 1. Clone and enter the repo
git clone https://github.com/YOUR_USERNAME/finance-dashboard.git
cd finance-dashboard

# 2. Create a virtual environment (recommended)
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run (no Google Sheets needed — uses local CSV)
streamlit run app.py
```

Your data will be saved to `data/*.csv` automatically.

---

## Enable Google Sheets (Optional but Recommended for Cloud)

### Step 1 — Create a Google Sheet
Create a new Google Sheet named **"Personal Finance Dashboard"** (or any name you prefer).
You don't need to add any tabs — the app creates them automatically.

### Step 2 — Create a GCP Service Account
1. Go to [console.cloud.google.com](https://console.cloud.google.com)
2. Create a new project (or use an existing one)
3. Enable the **Google Sheets API** and **Google Drive API**
4. Go to **IAM & Admin → Service Accounts** → Create a new service account
5. Under **Keys**, add a new JSON key — download the `.json` file

### Step 3 — Share your Sheet with the service account
Open your Google Sheet and share it (editor access) with the `client_email` from your JSON key file.

### Step 4 — Configure secrets
```bash
cp .streamlit/secrets.toml.example .streamlit/secrets.toml
```
Open `.streamlit/secrets.toml` and paste in the values from your downloaded JSON key.
Change `spreadsheet_name` if you named your sheet differently.

---

## Deploy to Streamlit Community Cloud (Free)

1. Push your code to a GitHub repo (can be private):
   ```bash
   git init
   git add .
   git commit -m "Initial finance dashboard"
   git remote add origin https://github.com/YOUR_USERNAME/finance-dashboard.git
   git push -u origin main
   ```

2. Go to [share.streamlit.io](https://share.streamlit.io) → **New app**

3. Select your repo, branch (`main`), and main file (`app.py`)

4. Click **Advanced settings** → paste the contents of your `secrets.toml` into the **Secrets** box

5. Click **Deploy** — your app goes live at `https://YOUR_APP.streamlit.app` in ~60 seconds

---

## Google Sheets Structure

The app auto-creates three tabs in your spreadsheet:

| Tab | Columns |
|-----|---------|
| `transactions` | date, type, category, description, amount |
| `investments`  | date, asset_type, ticker, action, quantity, price, total |
| `net_worth`    | date, cash, investments, real_estate, other_assets, mortgage, car_loan, credit_cards, other_debt, net_worth |

---

## File Structure

```
finance-dashboard/
├── app.py                        # Home: KPI summary + net worth chart
├── pages/
│   ├── 1_💰_Budget.py            # Income/expense forms + charts
│   ├── 2_📈_Investments.py       # Trade log + portfolio analysis
│   └── 3_🏦_Net_Worth.py         # Snapshot form + trend charts
├── utils/
│   ├── sheets.py                 # Google Sheets / CSV backend
│   └── charts.py                 # Plotly chart factory functions
├── data/                         # Local CSV files (gitignored)
├── .streamlit/
│   ├── config.toml               # Dark theme config
│   └── secrets.toml.example      # Secrets template
├── requirements.txt
└── .gitignore
```
"# FinanceDB" 
