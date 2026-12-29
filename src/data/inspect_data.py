import pandas as pd
from src.config import RAW

for path in sorted(RAW.glob("*.csv")):
    df = pd.read_csv(path)
    print(f"\n=== {path.name}: {len(df)} rows, {df.duplicated().sum()} duplicates ===")
    print(pd.DataFrame({"type": df.dtypes.astype(str), "missing": df.isna().sum()}))
    print(df.head(3).to_string(index=False))
