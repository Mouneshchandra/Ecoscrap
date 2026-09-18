from datetime import datetime, date

from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
from flask_login import (
    LoginManager,
    login_user,
    logout_user,
    login_required,
    current_user,
)

from config import Config
from models import db, Admin, WasteRate, Vehicle, Booking

login_manager = LoginManager()
login_manager.login_view = "admin_login"


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return Admin.query.get(int(user_id))

    register_public_routes(app)
    register_api_routes(app)
    register_admin_routes(app)
    register_cli(app)

    return app


# ---------------------------------------------------------------------------
# Public site
# ---------------------------------------------------------------------------
def register_public_routes(app):
    @app.route("/")
    def home():
        rates = WasteRate.query.all()
        return render_template("index.html", rates=rates)

    @app.route("/rates")
    def rates_page():
        rates = WasteRate.query.all()
        return render_template("rates.html", rates=rates)

    @app.route("/book")
    def booking_page():
        rates = WasteRate.query.all()
        return render_template("booking.html", rates=rates)

    @app.route("/contact")
    def contact_page():
        return render_template("contact.html")

    @app.route("/track/<int:booking_id>")
    def track_booking(booking_id):
        booking = Booking.query.get_or_404(booking_id)
        return render_template("track.html", booking=booking)


# ---------------------------------------------------------------------------
# Public + admin REST API
# ---------------------------------------------------------------------------
def register_api_routes(app):
    @app.get("/api/rates")
    def api_rates():
        rates = WasteRate.query.all()
        return jsonify([r.to_dict() for r in rates])

    @app.post("/api/bookings")
    def api_create_booking():
        data = request.get_json(silent=True) or request.form
        required = ["name", "email", "phone", "address", "waste_type",
                    "preferred_date", "preferred_time_slot"]
        missing = [f for f in required if not data.get(f)]
        if missing:
            return jsonify({"error": f"Missing fields: {', '.join(missing)}"}), 400

        try:
            preferred_date = datetime.strptime(data["preferred_date"], "%Y-%m-%d").date()
        except ValueError:
            return jsonify({"error": "preferred_date must be YYYY-MM-DD"}), 400

        if preferred_date < date.today():
            return jsonify({"error": "preferred_date cannot be in the past"}), 400

        booking = Booking(
            name=data["name"],
            email=data["email"],
            phone=data["phone"],
            address=data["address"],
            waste_type=data["waste_type"],
            preferred_date=preferred_date,
            preferred_time_slot=data["preferred_time_slot"],
            notes=data.get("notes"),
        )
        db.session.add(booking)
        db.session.commit()
        return jsonify({"message": "Booking created", "booking": booking.to_dict()}), 201

    @app.get("/api/bookings/<int:booking_id>")
    def api_get_booking(booking_id):
        booking = Booking.query.get_or_404(booking_id)
        return jsonify(booking.to_dict())

    # ---- admin-only endpoints below ----
    @app.get("/api/admin/bookings")
    @login_required
    def api_admin_list_bookings():
        status = request.args.get("status")
        query = Booking.query
        if status:
            query = query.filter_by(status=status)
        bookings = query.order_by(Booking.created_at.desc()).all()
        return jsonify([b.to_dict() for b in bookings])

    @app.patch("/api/admin/bookings/<int:booking_id>")
    @login_required
    def api_admin_update_booking(booking_id):
        booking = Booking.query.get_or_404(booking_id)
        data = request.get_json(silent=True) or {}

        if "status" in data:
            booking.status = data["status"]
        if "vehicle_id" in data:
            booking.vehicle_id = data["vehicle_id"] or None
        if "quantity_kg" in data:
            booking.quantity_kg = float(data["quantity_kg"]) if data["quantity_kg"] else None

        # auto-calculate the payout whenever we know quantity + rate
        if booking.quantity_kg is not None:
            rate = WasteRate.query.filter_by(category=booking.waste_type).first()
            if rate:
                booking.amount_due = round(rate.rate_per_kg * booking.quantity_kg, 2)

        if data.get("status") == "paid":
            booking.paid_at = datetime.utcnow()

        db.session.commit()
        return jsonify(booking.to_dict())

    @app.get("/api/admin/vehicles")
    @login_required
    def api_admin_list_vehicles():
        return jsonify([v.to_dict() for v in Vehicle.query.all()])

    @app.post("/api/admin/vehicles")
    @login_required
    def api_admin_create_vehicle():
        data = request.get_json(silent=True) or {}
        vehicle = Vehicle(
            name=data.get("name"),
            plate_number=data.get("plate_number"),
            driver_name=data.get("driver_name"),
            driver_phone=data.get("driver_phone"),
            status=data.get("status", "available"),
        )
        db.session.add(vehicle)
        db.session.commit()
        return jsonify(vehicle.to_dict()), 201

    @app.patch("/api/admin/vehicles/<int:vehicle_id>")
    @login_required
    def api_admin_update_vehicle(vehicle_id):
        vehicle = Vehicle.query.get_or_404(vehicle_id)
        data = request.get_json(silent=True) or {}
        for field in ["name", "plate_number", "driver_name", "driver_phone", "status"]:
            if field in data:
                setattr(vehicle, field, data[field])
        db.session.commit()
        return jsonify(vehicle.to_dict())

    @app.delete("/api/admin/vehicles/<int:vehicle_id>")
    @login_required
    def api_admin_delete_vehicle(vehicle_id):
        vehicle = Vehicle.query.get_or_404(vehicle_id)
        db.session.delete(vehicle)
        db.session.commit()
        return jsonify({"message": "Vehicle deleted"})

    @app.post("/api/admin/rates")
    @login_required
    def api_admin_upsert_rate():
        data = request.get_json(silent=True) or {}
        rate = WasteRate.query.filter_by(category=data.get("category")).first()
        if rate is None:
            rate = WasteRate(category=data.get("category"))
            db.session.add(rate)
        rate.label = data.get("label", rate.category)
        rate.rate_per_kg = float(data.get("rate_per_kg", 0))
        rate.image_url = data.get("image_url")
        db.session.commit()
        return jsonify(rate.to_dict()), 201


# ---------------------------------------------------------------------------
# Admin dashboard (server-rendered pages)
# ---------------------------------------------------------------------------
def register_admin_routes(app):
    @app.route("/admin/login", methods=["GET", "POST"])
    def admin_login():
        if request.method == "POST":
            username = request.form.get("username")
            password = request.form.get("password")
            admin = Admin.query.filter_by(username=username).first()
            if admin and admin.check_password(password):
                login_user(admin)
                return redirect(url_for("admin_dashboard"))
            flash("Invalid username or password", "error")
        return render_template("admin/login.html", body_class="admin-page")

    @app.route("/admin/logout")
    @login_required
    def admin_logout():
        logout_user()
        return redirect(url_for("admin_login"))

    @app.route("/admin")
    @app.route("/admin/dashboard")
    @login_required
    def admin_dashboard():
        stats = {
            "pending": Booking.query.filter_by(status="pending").count(),
            "assigned": Booking.query.filter_by(status="assigned").count(),
            "collected": Booking.query.filter_by(status="collected").count(),
            "paid": Booking.query.filter_by(status="paid").count(),
        }
        recent = Booking.query.order_by(Booking.created_at.desc()).limit(5).all()
        return render_template("admin/dashboard.html", stats=stats, recent=recent, body_class="admin-page")

    @app.route("/admin/requests")
    @login_required
    def admin_requests():
        vehicles = Vehicle.query.all()
        return render_template("admin/requests.html", vehicles=vehicles, body_class="admin-page")

    @app.route("/admin/vehicles")
    @login_required
    def admin_vehicles():
        return render_template("admin/vehicles.html", body_class="admin-page")

    @app.route("/admin/rates")
    @login_required
    def admin_rates():
        rates = WasteRate.query.all()
        return render_template("admin/rates.html", rates=rates, body_class="admin-page")


# ---------------------------------------------------------------------------
# CLI helpers: `flask seed` sets up tables + starter data
# ---------------------------------------------------------------------------
def register_cli(app):
    @app.cli.command("seed")
    def seed():
        """Create tables and seed an admin user + default waste rates."""
        db.create_all()

        if not Admin.query.filter_by(username=app.config["ADMIN_USERNAME"]).first():
            admin = Admin(username=app.config["ADMIN_USERNAME"])
            admin.set_password(app.config["ADMIN_PASSWORD"])
            db.session.add(admin)

        defaults = [
            ("plastic", "Plastic Bottles & Containers", 5,
             "https://recykal.com/wp-content/uploads/2023/09/2nd-blog.jpg"),
            ("electronics", "Electronic Gadgets", 30,
             "https://u4d2z7k9.rocketcdn.me/wp-content/uploads/2022/05/Untitled-design-30.jpg"),
            ("paper", "Used Paper & Cardboard", 10,
             "https://lh4.googleusercontent.com/proxy/Kwgw7jXhgNBsucM0f5_4lARtD6W4ork7xlv9nrvn5icwRlzkHYcYky-1zADuAfjD03dngQkMCkEVRRicfGu2y75-dMm24en51XSKPIiQyvh8E1f0"),
            ("glass", "Glass Bottles & Jars", 15,
             "https://www.greenpractices.in/public/uploads/all/czzMtVNW7Bf1EfcaPGmr3TtejXC8JM49f2xSoeKh.webp"),
            ("metal", "Scrap Metal & Aluminum", 40,
             "https://img.freepik.com/free-photo/dirty-dumped-objects-arrangement_23-2148996943.jpg"),
        ]
        for category, label, rate, image_url in defaults:
            if not WasteRate.query.filter_by(category=category).first():
                db.session.add(WasteRate(category=category, label=label,
                                          rate_per_kg=rate, image_url=image_url))

        db.session.commit()
        print(f"Seed complete. Admin login: {app.config['ADMIN_USERNAME']} / "
              f"{app.config['ADMIN_PASSWORD']}")


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
