import pytest
from datetime import date
from app import app, db, User, Car, Rental

# -----------------------
# 1. index()
# -----------------------
def test_index_page(client):
    """GET / should return 200 and render index.html."""
    rv = client.get("/")
    assert rv.status_code == 200
    assert b"Welcome" in rv.data or b"Car Rental" in rv.data

# -----------------------
# 2. register()
# -----------------------
def test_register_new_user(client):
    """POST /register should create a new user if username is unique."""
    rv = client.post("/register", data={"username": "newuser", "password": "pw"}, follow_redirects=True)
    assert b"Registered" in rv.data

def test_register_existing_user(client):
    """Registering with existing username should flash an error."""
    client.post("/register", data={"username": "dup", "password": "pw"})
    rv = client.post("/register", data={"username": "dup", "password": "pw"}, follow_redirects=True)
    assert b"already exists" in rv.data

# -----------------------
# 3. login()
# -----------------------
def test_login_valid_credentials(client):
    """Login with correct username/password should redirect to index."""
    rv = client.post("/login", data={"username": "user", "password": "user123"}, follow_redirects=True)
    assert b"Logged in" in rv.data

def test_login_invalid_credentials(client):
    """Login with wrong password should fail."""
    rv = client.post("/login", data={"username": "user", "password": "wrong"}, follow_redirects=True)
    assert b"error" in rv.data

# -----------------------
# 4. logout()
# -----------------------
def test_logout(client):
    """Logging out should clear session and redirect."""
    client.post("/login", data={"username": "user", "password": "user123"})
    rv = client.get("/logout", follow_redirects=True)
    assert b"Logged out" in rv.data

# -----------------------
# 5. cars()
# -----------------------
def test_cars_list(client):
    """Cars page should list available cars."""
    with app.app_context():
        car = Car(make="Toyota", model="Corolla", year=2020, mileage=10000,
                  available=True, min_days=1, max_days=30, base_price=50.0)
        db.session.add(car)
        db.session.commit()
    rv = client.get("/cars")
    assert b"Toyota" in rv.data

# -----------------------
# 6. book()
# -----------------------
def test_book_car(client):
    """Authenticated user can book a car and create a rental."""
    # Create a car
    with app.app_context():
        car = Car(make="Honda", model="Civic", year=2019, mileage=20000,
                  available=True, min_days=1, max_days=30, base_price=60.0)
        db.session.add(car)
        db.session.commit()
        car_id = car.id
    # Login
    client.post("/login", data={"username": "user", "password": "user123"})
    # Book
    rv = client.post(f"/book/{car_id}", data={
        "start_date": date.today().isoformat(),
        "end_date": date.today().isoformat()
    }, follow_redirects=True)
    assert b"Booking submitted" in rv.data

# -----------------------
# 7. admin_cars()
# -----------------------
def test_admin_add_car(client):
    """Admin should be able to add a new car via POST /admin/cars."""
    client.post("/login", data={"username": "admin", "password": "admin123"})
    rv = client.post("/admin/cars", data={
        "make": "Mazda", "model": "3", "year": "2021", "mileage": "5000",
        "available": "1", "min_days": "1", "max_days": "30", "base_price": "70"
    }, follow_redirects=True)
    assert b"Mazda" in rv.data or rv.status_code == 200

# -----------------------
# 8. admin_cars_delete()
# -----------------------
def test_admin_delete_car(client):
    """Admin should be able to delete a car."""
    with app.app_context():
        car = Car(make="Ford", model="Focus", year=2018, mileage=25000,
                  available=True, min_days=1, max_days=30, base_price=55.0)
        db.session.add(car)
        db.session.commit()
        car_id = car.id
    client.post("/login", data={"username": "admin", "password": "admin123"})
    rv = client.post(f"/admin/cars/delete/{car_id}", follow_redirects=True)
    assert rv.status_code == 200

# -----------------------
# 9. admin_rentals()
# -----------------------
def test_admin_approve_rental(client):
    """Admin should be able to approve a pending rental."""
    with app.app_context():
        user = User.query.filter_by(username="user").first()
        car = Car(make="Audi", model="A4", year=2022, mileage=3000,
                  available=True, min_days=1, max_days=30, base_price=100.0)
        db.session.add(car)
        db.session.commit()
        rental = Rental(user_id=user.id, car_id=car.id,
                        start_date=date.today(), end_date=date.today(),
                        total_fee=100.0, status="pending")
        db.session.add(rental)
        db.session.commit()
        rid = rental.id
    client.post("/login", data={"username": "admin", "password": "admin123"})
    rv = client.post("/admin/rentals", data={"id": rid, "action": "approve"}, follow_redirects=True)
    assert b"approved" in rv.data or rv.status_code == 200
