import os
from dotenv import load_dotenv

load_dotenv()

DEFAULT_CURRENCY = "INR"

def get_serpapi_key():
    return os.getenv("SERPAPI_KEY")

def get_google_api_key():
    return os.getenv("GOOGLE_API_KEY")

def ensure_keys():
    missing = []
    if not get_serpapi_key():
        missing.append("SERPAPI_KEY")
    if not get_google_api_key():
        missing.append("GOOGLE_API_KEY")
    if missing:
        raise RuntimeError(f"Missing required environment keys: {', '.join(missing)}")
