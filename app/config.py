import os
from dotenv import load_dotenv

load_dotenv()

DB_PATH = os.getenv("DB_PATH", "data/catalogo.db")
DEBUG = os.getenv("FLASK_DEBUG", "true").lower() == "true"