import pandas as pd
from src.config import RAW, PROCESSED, TABLES

DATES = ["completion_date", "start_date", "registration_date"]

def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")
    for col in df.columns:
        if df[col].dtype == object or pd.api.types.is_string_dtype(df[col]):
            df[col] = df[col].map(lambda v: v.strip() if isinstance(v, str) else v)
    if "month" in df:
        df["month"] = pd.to_datetime(df["month"], errors="coerce")
    for col in DATES:
        if col in df:
            df[col] = pd.to_datetime(df[col], errors="coerce")
    # Negative prices, counts or sizes are invalid. YoY columns may be negative.
    for col in df.select_dtypes("number").columns:
        if col.startswith(("price", "psf", "rent", "n_", "total_")) and not col.endswith("yoy"):
            df[col] = df[col].mask(df[col] < 0)
    return df.drop_duplicates().reset_index(drop=True)

def main():
    PROCESSED.mkdir(parents=True, exist_ok=True)
    for name in TABLES:
        df = clean_dataframe(pd.read_csv(RAW / f"{name}.csv"))
        df.to_csv(PROCESSED / f"{name}.csv", index=False)
        print(f"{name}: {len(df)} rows")

if __name__ == "__main__":
    main()
