import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()
ROOT = Path(__file__).resolve().parents[1]
RAW, PROCESSED, DOCS = ROOT / "data/raw", ROOT / "data/processed", ROOT / "data/docs"
DB = os.getenv("CLICKHOUSE_DATABASE", "dubai_real_estate")

# table name -> sort key
TABLES = {
    "market_monthly": ["month"], "market_yearly": ["year"], "market_bedrooms": ["code"],
    "communities": ["name"], "community_monthly": ["community", "month"],
    "community_yearly": ["community", "year"], "community_bedrooms": ["community", "code"],
    "rents_by_community": ["name"], "yields_by_community": ["name"],
    "areas": ["name"], "developers": ["name"], "projects": ["name"],
}
ATTRIBUTION = ("Data Dubai (datadubai.ae), Continental Club Property, based on Dubai Land "
               "Department open data (CC BY 4.0). Not an official DLD product.")
