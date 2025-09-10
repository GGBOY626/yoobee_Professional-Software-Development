import os

class Config:
    import os
    from urllib.parse import quote_plus
    from pathlib import Path
    BASE_DIR = Path(__file__).resolve().parent
    DEMO_SQLITE = os.getenv("DEMO_SQLITE", "0") == "1"
    SQLITE_PATH = os.getenv("SQLITE_PATH", str(BASE_DIR / "car_rental_demo.db"))
    USER = os.getenv("DB_USER", "root")
    PWD = quote_plus(os.getenv("DB_PASSWORD", "Yoobee@2025!"))  # 自动把@与!编码
    HOST = os.getenv("DB_HOST", "127.0.0.1")
    PORT = os.getenv("DB_PORT", "3306")
    DB = os.getenv("DB_NAME", "car_rental")

    if DEMO_SQLITE:
        SQLALCHEMY_DATABASE_URI = f"sqlite:///{SQLITE_PATH}"
    else:
        SQLALCHEMY_DATABASE_URI = f"mysql+pymysql://{USER}:{PWD}@{HOST}:{PORT}/{DB}"

    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-change-me")
    # price config
    PEAK_FACTOR = float(os.getenv("PEAK_FACTOR", "1.2"))
