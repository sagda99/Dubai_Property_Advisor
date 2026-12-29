import os
import clickhouse_connect
from src.config import DB

def get_client(readonly: bool = False, database: str = DB):
    prefix = "CLICKHOUSE_AI_" if readonly else "CLICKHOUSE_"
    return clickhouse_connect.get_client(
        host=os.environ["CLICKHOUSE_HOST"], user=os.environ[prefix + "USER"],
        password=os.environ[prefix + "PASSWORD"], secure=True, database=database)

if __name__ == "__main__":
    print(get_client(database="default").query("SELECT 1").result_rows)
