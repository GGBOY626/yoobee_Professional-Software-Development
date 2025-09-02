# tests/conftest.py
import os, sys, pytest

# 1) Ensure project root (folder that contains app.py) is on sys.path
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# 2) Force test DB to SQLite in-memory BEFORE importing app
os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")

@pytest.fixture
def client():
    """
    Flask test client with in-memory SQLite (never touches your MySQL).
    Lazy-import app/db to avoid import-time config issues.
    """
    from app import app, db, User  # lazy import here

    app.config["TESTING"] = True
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
    app.config["WTF_CSRF_ENABLED"] = False

    with app.test_client() as client:
        with app.app_context():
            db.create_all()
            # Seed users
            if not User.query.filter_by(username="admin").first():
                admin = User(username="admin", role="admin")
                admin.set_password("admin123")
                db.session.add(admin)
            if not User.query.filter_by(username="user").first():
                user = User(username="user", role="customer")
                user.set_password("user123")
                db.session.add(user)
            db.session.commit()
        yield client
        # with app.app_context():
        #     uri = app.config.get("SQLALCHEMY_DATABASE_URI", "")
        #     if uri.startswith("sqlite://"):
        #         db.drop_all()
