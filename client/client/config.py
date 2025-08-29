import os
from dotenv import load_dotenv
load_dotenv()

API_BASE = os.getenv("CW_API_BASE", "http://localhost:8008")
DB_PATH = os.path.abspath(os.getenv("CW_DB_PATH", "./data/climatewise.db"))
REQUEST_TIMEOUT = float(os.getenv("CW_TIMEOUT", "60"))
    