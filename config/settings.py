import os
from dotenv import load_dotenv

load_dotenv()

ADMIN_LOGIN_URL = "https://ottsmnew1.estpl.net:8982/admin_login"
ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "")
HEADLESS = os.getenv("HEADLESS", "false").lower() == "true"
SLOW_MO = int(os.getenv("SLOW_MO", "200"))
DEFAULT_TIMEOUT = 10_000
