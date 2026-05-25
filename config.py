import os
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("API_KEY")
API_URL = os.getenv("API_URL", "https://api.quantumnumbers.anu.edu.au")

if not API_KEY:
    raise ValueError("API_KEY no encontrada. Revisá tu .env")