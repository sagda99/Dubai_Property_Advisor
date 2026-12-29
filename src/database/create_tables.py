import pandas as pd
from src.config import DB, PROCESSED, TABLES
from src.data.clean_data import clean_dataframe
from src.database.connection import get_client

def read_processed(name):
    return clean_dataframe(pd.read_csv(PROCESSED / f"{name}.csv"))

def ch_type(s: pd.Series) -> str:
    if pd.api.types.is_datetime64_any_dtype(s): return "Date32"
    if pd.api.types.is_bool_dtype(s): return "Bool"
    if pd.api.types.is_integer_dtype(s): return "Int64"
    if pd.api.types.is_float_dtype(s): return "Float64"
    return "String"

def ddl(name, df, table=None):
    keys = TABLES[name]
    cols = []
    for c in df.columns:
        t = ch_type(df[c])
        cols.append(f"`{c}` {t if c in keys else f'Nullable({t})'}")
    return (f"CREATE TABLE {table or name} ({', '.join(cols)}) "
            f"ENGINE = MergeTree ORDER BY ({', '.join(keys)})")

def main():
    get_client(database="default").command(f"CREATE DATABASE IF NOT EXISTS {DB}")
    client = get_client()
    for name in TABLES:  # full reload, so reruns never duplicate rows
        client.command(f"DROP TABLE IF EXISTS {name}")
        client.command(ddl(name, read_processed(name)))
        print("Created", name)

if __name__ == "__main__":
    main()
