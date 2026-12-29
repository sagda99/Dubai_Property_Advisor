from src.config import TABLES
from src.database.connection import get_client
from src.database.create_tables import read_processed

def main():
    client = get_client()
    for name in TABLES:
        df = read_processed(name)
        client.command(f"TRUNCATE TABLE {name}")
        client.insert_df(name, df.astype(object).where(df.notna(), None))
        count = client.query(f"SELECT count() FROM {name}").result_rows[0][0]
        if count != len(df):
            raise RuntimeError(f"{name}: CSV {len(df)} rows, database {count}")
        print(f"{name}: {count} rows OK")

if __name__ == "__main__":
    main()
