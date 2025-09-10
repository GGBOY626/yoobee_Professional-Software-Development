from datetime import date, timedelta

from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from config import Config
import os, sqlite3
from sqlalchemy import event
from sqlalchemy.engine import Engine


@event.listens_for(Engine, "connect")
def _set_sqlite_pragma(dbapi_connection, connection_record):
    try:
        if isinstance(dbapi_connection, sqlite3.Connection):
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON;")
            cursor.close()
    except Exception:
        pass



app = Flask(__name__)
app.config.from_object(Config)
db = SQLAlchemy(app)

# =======================
# Object Relational Mapping
# =======================
class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.Enum('customer','admin'), default='customer', nullable=False)

    def set_password(self, pwd: str):
        self.password_hash = generate_password_hash(pwd)

    def check_password(self, pwd: str) -> bool:
        return check_password_hash(self.password_hash, pwd)

    @property
    def is_admin(self) -> bool:
        return self.role == 'admin'


class Car(db.Model):
    __tablename__ = "cars"
    id = db.Column(db.Integer, primary_key=True)
    make = db.Column(db.String(64), nullable=False)
    model = db.Column(db.String(64), nullable=False)
    year = db.Column(db.SmallInteger, nullable=False)
    mileage = db.Column(db.Integer, nullable=False, default=0)
    available = db.Column(db.Boolean, nullable=False, default=True)
    min_days = db.Column(db.Integer, nullable=False, default=1)
    max_days = db.Column(db.Integer, nullable=False, default=30)
    base_price = db.Column(db.Numeric(10,2), nullable=False)


class Rental(db.Model):
    __tablename__ = "rentals"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    car_id  = db.Column(db.Integer, db.ForeignKey("cars.id"),  nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    end_date   = db.Column(db.Date, nullable=False)
    total_fee  = db.Column(db.Numeric(10,2), nullable=False, default=0)
    status     = db.Column(db.Enum('pending','approved','rejected'), nullable=False, default='pending')


def current_user():
    uid = session.get("uid")
    if not uid: return None
    return db.session.get(User, uid)
# prevent skip the login step
def login_required(fn):
    def wrapper(*args, **kwargs):
        if not current_user():
            flash("Please login first.")
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    wrapper.__name__ = fn.__name__
    return wrapper
# limit authority
def admin_required(fn):
    def wrapper(*args, **kwargs):
        u = current_user()
        if not u or not u.is_admin:
            flash("Admin only.")
            return redirect(url_for("index"))
        return fn(*args, **kwargs)
    wrapper.__name__ = fn.__name__
    return wrapper

# =======================
# price
# =======================
def is_peak(d: date) -> bool:
    # weekday
    return d.weekday() >= 5

def long_rent_discount(days: int) -> float:
    if days >= 14: return 0.85
    if days >= 7:  return 0.90
    return 1.0

def quote_price(car: Car, start: date, end: date) -> float:
    assert end >= start
    days = (end - start).days + 1
    total = 0.0
    curr = start
    while curr <= end:
        factor = app.config["PEAK_FACTOR"] if is_peak(curr) else 1.0
        total += float(car.base_price) * factor
        curr += timedelta(days=1)
    return round(total * long_rent_discount(days), 2)

def is_sqlite_demo() -> bool:
    uri = app.config.get("SQLALCHEMY_DATABASE_URI", "")
    return uri.startswith("sqlite:///") and os.getenv("DEMO_SQLITE", "0") == "1"

def seed_demo_data():
    """Seed demo data (only when running in SQLite demo mode)"""
    if User.query.first():
        return

    admin = User(username="admin", role="admin")
    admin.set_password("admin123")
    user = User(username="user", role="customer")
    user.set_password("user123")
    db.session.add_all([admin, user])

    cars = [
        Car(make="Toyota", model="Corolla", year=2020, mileage=35000, available=True,
            min_days=1, max_days=30, base_price=60.00),
        Car(make="Honda", model="Civic", year=2019, mileage=42000, available=True,
            min_days=1, max_days=30, base_price=58.00),
        Car(make="BMW", model="3", year=2022, mileage=8000, available=True,
            min_days=2, max_days=15, base_price=120.00),
    ]
    db.session.add_all(cars)
    db.session.commit()


with app.app_context():
    if is_sqlite_demo():
        db.create_all()
        if db.session.query(User).count() == 0:
            print("[DEMO] Seeding demo data...")
            seed_demo_data()
            print("[DEMO] Seed complete.")
        else:
            print("[DEMO] Demo data already present.")

# =======================
# route
# =======================
@app.route("/")
def index():
    return render_template("index.html", user=current_user())

@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username","").strip()
        password = request.form.get("password","").strip()
        if not username or not password:
            flash("Username and password required.")
            return redirect(url_for("register"))
        if User.query.filter_by(username=username).first():
            flash("Username already exists.")
            return redirect(url_for("register"))
        u = User(username=username)
        u.set_password(password)
        db.session.add(u)
        db.session.commit()
        flash("Registered. Please login.")
        return redirect(url_for("login"))
    return render_template("register.html")

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username","").strip()
        password = request.form.get("password","").strip()
        u = User.query.filter_by(username=username).first()
        if not u or not u.check_password(password):
            flash("username or password error")
            return redirect(url_for("login"))
        session["uid"] = u.id
        flash("Logged in.")
        return redirect(url_for("index"))
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.pop("uid", None)
    flash("Logged out.")
    return redirect(url_for("index"))

# query cars
@app.route("/cars")
def cars():
    items = Car.query.filter_by(available=True).order_by(Car.make, Car.model).all()
    return render_template("cars.html", items=items, user=current_user())

# price calculate
@app.route("/book/<int:car_id>", methods=["GET","POST"])
@login_required
def book(car_id):
    car = db.session.get(Car, car_id)
    if not car or not car.available:
        flash("Car not available.")
        return redirect(url_for("cars"))
    if request.method == "POST":
        start = date.fromisoformat(request.form["start_date"])
        end   = date.fromisoformat(request.form["end_date"])
        days = (end - start).days + 1
        if days < car.min_days or days > car.max_days or end < start:
            flash(f"Invalid duration. Allowed {car.min_days}~{car.max_days} days.")
            return redirect(url_for("book", car_id=car.id))
        # calculate price
        total = quote_price(car, start, end)
        r = Rental(user_id=current_user().id, car_id=car.id,
                   start_date=start, end_date=end,
                   total_fee=total, status='pending')
        db.session.add(r)
        db.session.commit()
        flash("Booking submitted, pending approval.")
        return redirect(url_for("index"))
    return render_template("booking.html", car=car, user=current_user())

# manage
@app.route("/admin/cars", methods=["GET","POST"])
@admin_required
def admin_cars():
    if request.method == "POST":
        # add or update
        cid = request.form.get("id")
        data = dict(
            make=request.form["make"],
            model=request.form["model"],
            year=int(request.form["year"]),
            mileage=int(request.form["mileage"]),
            available=bool(int(request.form.get("available", "1"))),
            min_days=int(request.form["min_days"]),
            max_days=int(request.form["max_days"]),
            base_price=float(request.form["base_price"]),
        )
        if cid:
            car = db.session.get(Car, int(cid))
            for k, v in data.items(): setattr(car, k, v)
        else:
            car = Car(**data)
            db.session.add(car)
        db.session.commit()
        return redirect(url_for("admin_cars"))
    items = Car.query.order_by(Car.id.desc()).all()
    return render_template("admin_cars.html", items=items, user=current_user())

@app.route("/admin/cars/delete/<int:car_id>", methods=["POST"])
@admin_required
def admin_cars_delete(car_id):
    car = db.session.get(Car, car_id)
    if car:
        db.session.delete(car)
        db.session.commit()
    return redirect(url_for("admin_cars"))

# manage get permit
@app.route("/admin/rentals", methods=["GET","POST"])
@admin_required
def admin_rentals():
    if request.method == "POST":
        rid = int(request.form["id"])
        action = request.form["action"]
        r = db.session.get(Rental, rid)
        if r and r.status == 'pending':
            if action == "approve":
                r.status = 'approved'

                car = db.session.get(Car, r.car_id)
                car.available = False
            elif action == "reject":
                r.status = 'rejected'
            db.session.commit()
        return redirect(url_for("admin_rentals"))
    # items = Rental.query.order_by(Rental.id.desc()).all()
    items = db.session.query(Rental, Car).join(Car, Rental.car_id == Car.id).order_by(Rental.id.desc()).all()
    return render_template("admin_rentals.html", items=items, user=current_user())

if __name__ == "__main__":
    app.run(debug=True)
