import os
import requests
import json
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("SR_API_KEY")
ACCESS_LEVEL = os.getenv("SR_ACCESS_LEVEL", "trial")
LANG = os.getenv("SR_LANG", "en")
VERSION = "v3"

BASE = f"https://api.sportradar.com/tennis/{ACCESS_LEVEL}/{VERSION}/{LANG}"
HEADERS = {"x-api-key": API_KEY}

def fetch_and_save(endpoint: str, filename: str, out_dir: str = "json_files"):
    os.makedirs(out_dir, exist_ok=True)
    url = f"{BASE}/{endpoint}.json"
    resp = requests.get(url, headers=HEADERS, timeout=30)
    resp.raise_for_status()
    data = resp.json()

    out_path = os.path.join(out_dir, filename)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"Saved: {out_path}")

def main():
    fetch_and_save("competitions", "competitions.json")
    fetch_and_save("complexes", "complexes.json")
    fetch_and_save("double_competitors_rankings", "doubles_rankings.json")

if __name__ == "__main__":
    main()
