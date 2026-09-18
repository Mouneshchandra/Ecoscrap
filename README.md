# EcoScrap – Smart Scrap Collection Platform

A working Flask + SQLAlchemy backend for the scrap-collection site, built on top
of your original EcoFree design. It replaces the old `localStorage` booking
form with a real database and REST API, and adds an admin panel to manage
requests, vehicles, and rates.

## What's included

```
ecoscrap/
├── app.py              # Flask app: routes, REST API, admin pages
├── models.py            # SQLAlchemy models (Admin, WasteRate, Vehicle, Booking)
├── config.py            # Reads settings from .env
├── requirements.txt
├── .env.example
├── static/
│   ├── css/style.css     # Same green EcoFree theme, cleaned up
│   └── js/
│       ├── main.js       # Public booking form (fetch -> /api/bookings)
│       └── admin.js      # Admin dashboard interactions
└── templates/
    ├── base.html, index.html, track.html
    └── admin/login.html, dashboard.html, requests.html, vehicles.html, rates.html
```

**How the pieces fit together**
- The public experience is split into dedicated pages: `/` for the overview,
   `/rates` for live scrap rates, `/book` for pickup scheduling, and `/contact`
   for support details. The responsive navigation keeps each experience focused
   instead of stacking every workflow on one page.
- The pickup form pulls its waste categories from the database and POSTs JSON
   to `/api/bookings` without a page reload.
- Every booking gets a tracking page at `/track/<id>`.
- The admin logs in at `/admin/login` and can:
  - see stats and recent requests on `/admin/dashboard`
  - assign a vehicle, record collected weight, and change status on
    `/admin/requests` (amount due is auto-calculated as `rate × quantity`)
  - manage vehicles at `/admin/vehicles`
  - manage/add scrap rate categories at `/admin/rates`
- All of the above talk to a REST API under `/api/...` and `/api/admin/...`
  (the admin ones require login), so you can also call them from a mobile
  app or Postman later.

## 1. Run it locally in VS Code

1. **Install VS Code extensions**: Python (Microsoft) and, optionally,
   SQLTools if you want to browse MySQL from inside VS Code.

2. **Open the folder** `File > Open Folder...` and select the `ecoscrap`
   folder.

3. **Create a virtual environment** (VS Code will usually offer to do this
   for you when it detects `requirements.txt` — accept the prompt, or run
   manually in the integrated terminal, `` Ctrl+` ``):

   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # macOS/Linux:
   source venv/bin/activate

   pip install -r requirements.txt
   ```

   In VS Code, press `Ctrl+Shift+P` → "Python: Select Interpreter" → choose
   the `venv` one, so the editor and the terminal agree on which Python to use.

4. **Create your `.env` file**:

   ```bash
   cp .env.example .env
   ```

   To start fast, leave `DATABASE_URL` commented out — the app will use a
   local SQLite file (`ecoscrap_dev.db`) automatically, so you don't need
   MySQL installed just to try it out. Skip to step 6.

5. **(Optional but recommended before deploying) switch to MySQL:**
   - Install MySQL locally (e.g. via MySQL Workbench / XAMPP), or use a free
     cloud MySQL like [Railway](https://railway.app) or [Aiven](https://aiven.io).
   - Create a database, e.g.:
     ```sql
     CREATE DATABASE ecoscrap CHARACTER SET utf8mb4;
     ```
   - In `.env`, set:
     ```
     DATABASE_URL=mysql+pymysql://root:yourpassword@localhost:3306/ecoscrap
     ```

6. **Create the tables and seed starter data** (admin user + default rates):

   ```bash
   set FLASK_APP=app.py        # Windows (cmd)
   $env:FLASK_APP="app.py"     # Windows (PowerShell)
   export FLASK_APP=app.py     # macOS/Linux

   flask seed
   ```

   This prints the admin login it created (default `admin` / `admin123` —
   change `ADMIN_USERNAME` / `ADMIN_PASSWORD` in `.env` before you seed if
   you want different credentials).

7. **Run the app**, either with the debugger (`F5`, choose "Python: Flask")
   or from the terminal:

   ```bash
   python app.py
   ```

   Visit `http://127.0.0.1:5000/` for the public site and
   `http://127.0.0.1:5000/admin/login` for the admin panel.

### Re-seeding / resetting

Running `flask seed` again is safe — it only creates the admin user and
default rate categories if they don't already exist; it never deletes data.
If you want a clean slate, stop the app, delete `ecoscrap_dev.db` (SQLite)
or drop the tables (MySQL), then run `flask seed` again.

## 2. Deploy it

The simplest free path is **Render** (web app) + a small managed **MySQL**
database (Railway or Aiven both have free/cheap tiers).

### A. Get a MySQL database
1. Create a MySQL instance on Railway, Aiven, or PlanetScale.
2. Copy the connection string they give you and convert it to the
   `mysql+pymysql://` form if needed, e.g.:
   ```
   mysql+pymysql://USER:PASSWORD@HOST:PORT/DBNAME
   ```

### B. Push your code to GitHub
```bash
git init
git add .
git commit -m "EcoScrap initial version"
git branch -M main
git remote add origin https://github.com/<you>/ecoscrap.git
git push -u origin main
```
(Add a `.gitignore` with `venv/`, `.env`, `*.db` so you don't commit secrets
or your local database.)

### C. Create the web service on Render
1. On [render.com](https://render.com), click **New > Web Service** and
   connect your GitHub repo.
2. Build command: `pip install -r requirements.txt`
3. Start command: `gunicorn app:app`
4. Add environment variables (from your `.env`, but pointing at your real
   MySQL): `SECRET_KEY`, `DATABASE_URL`, `ADMIN_USERNAME`, `ADMIN_PASSWORD`.
5. Deploy. Once it's live, open the Render **Shell** tab for your service and
   run `flask seed` once to create tables and the admin account in the
   production database.

That's it — your public URL from Render is now a live, working EcoScrap
site backed by MySQL, with the admin panel reachable at `/admin/login`.

## Notes / next steps you may want
- Payments here are computed automatically as `rate × quantity_kg`, recorded
  as `amount_due` on the booking, and marked `paid` once you set the status —
  wiring this up to a real payment gateway (e.g. Razorpay/UPI payout) would
  be the natural next step given this is aimed at the Indian market.
- Email/SMS notifications on status change aren't wired up yet; Flask-Mail
  or a service like Twilio would slot in cleanly at the point where
  `api_admin_update_booking` changes `status`.
- For production, always change `SECRET_KEY` and the admin password, and
  set `debug=False` (already the default when run via `gunicorn`).
