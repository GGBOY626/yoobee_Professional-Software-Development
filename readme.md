# Car Rental System

A simple **Car Rental Management System** built with **Flask, SQLAlchemy, and MySQL**.  
This project is part of the **MSE800 – Professional Software Engineering** course.

It demonstrates:
- Object-Oriented Programming (OOP) and design patterns  
- Database integration with MySQL  
- Role-based access (Customer vs Admin)  
- An **innovative feature: Dynamic Pricing** (weekend peak factor + long-term discounts)  
- UML artifacts (Use Case, Class, Sequence diagrams)  

---

## 🚀 Features

- User Registration & Login** (with hashed passwords)  
- **Customers** can:
  - Browse available cars  
  - Preview rental price breakdown (base/day, weekend peak factor, discount, total)  
  - Submit rental booking requests  
- **Admins** can:
  - Manage cars (CRUD operations)  
  - Approve or reject rental requests  
- **Dynamic Pricing**:
  - Weekend/holiday factor (×1.2, configurable)  
  - Long-term discount (≥7 days ×0.9, ≥14 days ×0.85)  
  - Price breakdown preview before booking  

---

## 🛠️ Tech Stack

- **Backend**: Python 3.10.4 
- **Frontend**: Jinja2 templates (minimal HTML, extendable)  
- **Database**: MySQL 8.0.43 (via SQLAlchemy + PyMySQL)  
- **ORM/Migrations**: Flask-SQLAlchemy (Alembic optional)  
- **Testing**: Pytest  
- **Tools**: Black / Flake8 for code formatting  

---

## 📂 Project Structure
```car_rental/
├─ app.py # Main Flask application
├─ config.py # Configuration (DB URL, secret key, pricing factor)
├─ run_demo.bat (script for temporary start(Release Build Zip))
├─ sql(create database and table in mysql)
├─ requirements.txt(include need package)
├─ car_rental_demo.db(sqlite data,for temporary use,function show)
├─ templates/ # Jinja2 HTML templates
│ ├─ base.html
│ ├─ index.html
│ ├─ login.html
│ ├─ register.html
│ ├─ cars.html
│ ├─ booking.html
│ ├─ admin_cars.html
│ └─ admin_rentals.html
├─ static/
│ └─ styles.css
├─ tests/ # Unit tests
  ├─ test_route.py
  ├─ conftest.py
```


---

## ⚙️ Installation

### Option 1 – **Quick Demo Mode (SQLite, recommended for evaluation)**

1. Download and unzip the project.  
2. Use terminal to start .\ **`run_demo.bat`**.(only for windows)  

   The script will:  
   - Ensure Python 3.10 environment is ready (create `.venv` if missing).  
   - Install dependencies from `requirements.txt`.  
   - Enable `DEMO_SQLITE=1` to use **SQLite** instead of MySQL.  
   - Start the Flask server at [http://127.0.0.1:5000](http://127.0.0.1:5000).  

**Script content:**
```bat
cd /d "%~dp0"

if not exist ".venv\Scripts\activate.bat" (
  py -3.10 -m venv .venv
)

call .venv\Scripts\activate.bat

python -m pip install -U pip
python -m pip install -i https://pypi.org/simple -r requirements.txt

set DEMO_SQLITE=1
python app.py

🔑 Default accounts in demo mode:

Admin: admin / admin123

User: user / user123
---




Option 2 – Full Setup with MySQL

1. use document name sql to generate data.

2. Set environment variables:

setx DATABASE_URL "mysql+pymysql://root:password@127.0.0.1:3306/car_rental"
setx SECRET_KEY "dev-secret"
setx PEAK_FACTOR "1.2"

3. Install dependencies:

pip install -r requirements.txt


4. Run the application:

python app.py

Server starts at: http://127.0.0.1:5000

🔑 Default accounts in demo mode:

Admin: ray / 123654

User: tom / 123456

Routes

/ → Homepage

/register → User registration

/login → User login

/cars → Browse available cars

/book/<car_id> → Preview price breakdown & book a car

/admin/cars → Admin car management

/admin/rentals → Admin rental approvals

🧪 Running Tests

Unit tests cover:

Pricing service (weekend factor, discounts, edge cases)

Validation (min/max rental days)

Workflow state machine (approve/reject rules)

Run tests with:

pytest -q


✅ All tests should pass (green).

📝 Code Style

Formatting: Black

Linting: Flake8

Naming conventions:

Classes → PascalCase

Functions/variables → snake_case

Constants → UPPERCASE

Run formatters:

black .
flake8 .

🌟 Future Improvements

Add time-slot conflict checking (so cars can be reused after a rental period).

REST API endpoints (JSON) for integration with a modern frontend (React/Vue).

Payment gateway integration.

Docker support for containerized deployment.

👤 Author

Student: Wei Zheng

Course: MSE800 – Professional Software Engineering

Institution: Yoobee Colleges, New Zealand
