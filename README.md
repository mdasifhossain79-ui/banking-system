# 💳 Personal Banking & Credit Card Management System

A professional financial management web app for tracking bank accounts,
credit cards, transactions, and cash flow — built with Streamlit,
SQLAlchemy, and Plotly.

## Status: Sprints 1–8 Complete ✅

- [x] Sprint 1 — Foundation (project structure, database, navigation, theme)
- [x] Sprint 2 — Credit Card CRUD
- [x] Sprint 3 — Bank Account CRUD
- [x] Sprint 4 — Transactions (auto-updates linked balances/dues)
- [x] Sprint 5 — Full Dashboard (charts, recent transactions, due dates)
- [x] Sprint 6 — Reports & Exports (Excel/PDF)
- [x] Sprint 7 — Authentication (login/register, per-user data)
- [x] Sprint 8 — Settings (currency, theme, notifications, backup/restore)
- [ ] Cloud Deployment (Supabase + Streamlit Community Cloud)

## Project Structure

```
banking-system/
├── app.py                   # Entry point + central router (st.Page / st.navigation)
├── config.py                 # App-wide constants (paths, currency, etc.)
├── database.py                # SQLAlchemy engine/session/Base setup
├── requirements.txt
├── assets/
│   ├── style.css               # Custom fintech dark theme (+ light overrides)
│   └── uploads/                # Transaction receipt attachments
├── database/
│   └── banking.db              # SQLite file (auto-created on first run)
├── models/
│   ├── user.py
│   ├── bank.py
│   ├── credit_card.py
│   ├── transaction.py           # includes Category model too
│   └── settings.py               # per-user currency/theme/notification prefs
├── pages/                        # Plain filenames — icons are set in app.py, not
│   │                              # the filename, so nothing breaks on Windows zip
│   │                              # tools that mangle UTF-8/emoji filenames.
│   ├── login.py
│   ├── dashboard.py
│   ├── credit_cards.py
│   ├── bank_accounts.py
│   ├── transactions.py
│   ├── reports.py
│   └── settings.py
└── utils/
    ├── helper.py                # CSS loader, currency formatting, KPI card HTML
    ├── auth.py                   # bcrypt password hashing, login/register/session
    ├── ledger.py                  # keeps account balances / card dues in sync
    ├── charts.py                   # themed Plotly chart builders
    └── export.py                    # Excel (openpyxl) / PDF (reportlab) reports
```

## Getting Started

1. **Create a virtual environment** (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate   # Windows: venv\Scripts\activate
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the app**:
   ```bash
   streamlit run app.py
   ```

   The database file is created automatically on first run at
   `database/banking.db` — nothing to configure.

4. Open the URL Streamlit prints (usually `http://localhost:8501`), then
   register an account from the Login page to get started.

## Design Notes

- **Why SQLAlchemy from day one, even for SQLite?** So a future move to
  Postgres/Supabase is a one-line change to `DATABASE_URL` in
  `config.py` — no model or query code changes anywhere else.
- **Why `expire_on_commit=False` in `database.py`?** Pages routinely
  load data inside a `with get_session() as db:` block and read it
  again after that block closes. Without this flag, SQLAlchemy
  "expires" objects on commit and tries to silently re-fetch them on
  next access — which fails once the session is gone
  (`DetachedInstanceError`). Disabling it means "trust what's already
  loaded," which matches this app's short-lived-session pattern.
- **Why plain ASCII filenames in `pages/`, with icons set in `app.py`?**
  The original design put emoji directly in filenames (e.g.
  `2_📊_Dashboard.py`) so Streamlit's old auto-discovery would show
  icons in the sidebar. That broke on Windows when zip tools extracted
  those filenames using the wrong text encoding, turning emoji into
  garbled characters. Routing through `st.Page(icon="📊", ...)` in
  `app.py` keeps the same visual result without depending on the
  filesystem correctly round-tripping emoji through a zip file.
- **Why CSS variables in `style.css`?** So the Settings page's
  dark/light theme toggle only needs to override variable values (see
  `LIGHT_THEME_OVERRIDE` in `utils/helper.py`), not rewrite every rule.
- **Why is Settings its own database table (`UserSettings`) instead of
  columns on `User`?** Matches the normalized DB design from the
  original roadmap, and lets preferences grow independently of the
  user/auth table.
- **Why does `app.py` decide which pages to register based on login
  state?** Pages not passed to `st.navigation()` aren't reachable at
  all — logged in or not. That makes the navigation list itself the
  access-control gate, instead of needing a repeated check at the top
  of every page.

## Known Limitations / Next Steps

- Currency and theme preferences apply to KPI cards and page chrome;
  Plotly chart colors in `utils/charts.py` are currently dark-themed
  regardless of the light/dark toggle.
- Backup/Restore operates on the single shared SQLite file — restoring
  affects every user's data, not just the account that performed the
  restore. Fine for personal/local use; would need per-tenant handling
  before any multi-user cloud deployment.
- Cloud deployment (GitHub + Streamlit Community Cloud + Supabase) is
  the one item left on the original roadmap.
