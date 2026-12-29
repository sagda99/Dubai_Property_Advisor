from functools import lru_cache
from src.database.connection import get_client

MAX_ROWS = 50

@lru_cache
def _client():
    return get_client(readonly=True)

def run(sql: str, **params) -> list[dict]:
    result = _client().query(sql, parameters=params)
    return [dict(zip(result.column_names, row)) for row in result.result_rows]

def cap(limit) -> int:
    return max(1, min(int(limit), MAX_ROWS))
