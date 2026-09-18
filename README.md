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
## EcoScrap

EcoScrap is a Flask-based scrap collection platform. Customers can view live scrap rates, schedule doorstep pickups, and track their booking. Staff can manage requests, vehicles, rates, and payouts from the admin panel.

## Features

- Dedicated public pages for home, rates, booking, contact, and tracking
- Database-backed pickup bookings with live status updates
- Automatic payout calculation from scrap type and collected weight
- Admin dashboard for requests, vehicles, and scrap rates
- Responsive UI built with Jinja templates, CSS, and vanilla JavaScript

## Tech Stack

- Flask 3
- Flask-SQLAlchemy
- Flask-Login
- SQLite by default, with MySQL support
- HTML, CSS, and vanilla JavaScript

## Run Locally

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
flask --app app seed
python app.py
```

Open `http://127.0.0.1:5000/` in your browser.

## Main Pages

| Page | URL |
| --- | --- |
| Home | `/` |
| Scrap rates | `/rates` |
| Book a pickup | `/book` |
| Contact | `/contact` |
| Admin login | `/admin/login` |
| Admin dashboard | `/admin/dashboard` |

## Admin Login

The default development credentials are:

```text
Username: admin
Password: admin123
```

Set `ADMIN_USERNAME`, `ADMIN_PASSWORD`, and `SECRET_KEY` in `.env` before using the app publicly.

## Configuration

Copy `.env.example` to `.env` to customize the application. SQLite is used automatically when `DATABASE_URL` is not set.

The project is also available on [GitHub](https://github.com/Mouneshchandra/Ecoscrap).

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
