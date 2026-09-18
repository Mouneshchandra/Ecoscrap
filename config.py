import os
from dotenv import load_dotenv

load_dotenv()

basedir = os.path.abspath(os.path.dirname(__file__))


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-change-me")

    # Example values:
    #   Local MySQL:  mysql+pymysql://root:password@localhost:3306/ecoscrap
    #   Aiven/PlanetScale/Railway will give you a full connection string too.
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        f"sqlite:///{os.path.join(basedir, 'ecoscrap_dev.db')}",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # First admin account, created automatically the first time you run
    # `flask seed` (see README). Change these in your .env for production.
    ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin")
    ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "admin123")
