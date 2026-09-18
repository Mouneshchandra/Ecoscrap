from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class Admin(UserMixin, db.Model):
    __tablename__ = "admins"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class WasteRate(db.Model):
    __tablename__ = "waste_rates"

    id = db.Column(db.Integer, primary_key=True)
    category = db.Column(db.String(50), unique=True, nullable=False)  # plastic, paper, metal, glass, e-waste
    label = db.Column(db.String(100), nullable=False)
    rate_per_kg = db.Column(db.Float, nullable=False, default=0)
    image_url = db.Column(db.String(500))
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "category": self.category,
            "label": self.label,
            "rate_per_kg": self.rate_per_kg,
            "image_url": self.image_url,
        }


class Vehicle(db.Model):
    __tablename__ = "vehicles"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    plate_number = db.Column(db.String(50), unique=True, nullable=False)
    driver_name = db.Column(db.String(100))
    driver_phone = db.Column(db.String(30))
    status = db.Column(db.String(20), default="available")  # available, on_route, maintenance

    bookings = db.relationship("Booking", backref="vehicle", lazy=True)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "plate_number": self.plate_number,
            "driver_name": self.driver_name,
            "driver_phone": self.driver_phone,
            "status": self.status,
        }


class Booking(db.Model):
    __tablename__ = "bookings"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(30), nullable=False)
    address = db.Column(db.String(300), nullable=False)

    waste_type = db.Column(db.String(50), nullable=False)
    preferred_date = db.Column(db.Date, nullable=False)
    preferred_time_slot = db.Column(db.String(50), nullable=False)
    notes = db.Column(db.String(500))

    status = db.Column(db.String(20), default="pending")
    # pending -> assigned -> collected -> paid  (or cancelled at any point)

    vehicle_id = db.Column(db.Integer, db.ForeignKey("vehicles.id"), nullable=True)

    quantity_kg = db.Column(db.Float, nullable=True)     # filled in after collection
    amount_due = db.Column(db.Float, nullable=True)       # computed from rate * quantity
    paid_at = db.Column(db.DateTime, nullable=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "phone": self.phone,
            "address": self.address,
            "waste_type": self.waste_type,
            "preferred_date": self.preferred_date.isoformat() if self.preferred_date else None,
            "preferred_time_slot": self.preferred_time_slot,
            "notes": self.notes,
            "status": self.status,
            "vehicle": self.vehicle.to_dict() if self.vehicle else None,
            "quantity_kg": self.quantity_kg,
            "amount_due": self.amount_due,
            "paid_at": self.paid_at.isoformat() if self.paid_at else None,
            "created_at": self.created_at.isoformat(),
        }
