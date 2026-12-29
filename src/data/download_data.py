import requests
from src.config import RAW, TABLES

BASE = "https://raw.githubusercontent.com/datadubai/dubai-real-estate-dld/main/data/"

def main():
    RAW.mkdir(parents=True, exist_ok=True)
    for name in TABLES:
        r = requests.get(f"{BASE}{name}.csv", timeout=60)
        r.raise_for_status()
        (RAW / f"{name}.csv").write_bytes(r.content)
        print(f"Downloaded {name}.csv ({len(r.content):,} bytes)")

if __name__ == "__main__":
    main()
