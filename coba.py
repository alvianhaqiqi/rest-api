import os
import requests
from dotenv import load_dotenv

load_dotenv()

url = os.getenv("SUPABASE_URL")
key = os.getenv("SUPABASE_KEY")
table = os.getenv("TABLE")

print("URL:", url)
print("KEY:", key[:20] + "..." if key else "None")
print("TABLE:", table)

headers = {
    "apikey": key,
    "Authorization": f"Bearer {key}"
}

r = requests.get(f"{url}/rest/v1/{table}?select=*", headers=headers)
print("STATUS:", r.status_code)
print("RESPONSE:", r.text[:300])