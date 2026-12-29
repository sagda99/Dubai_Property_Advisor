import os
import pytest
from src.config import TABLES

pytestmark = pytest.mark.skipif(not os.getenv("RUN_DB_TESTS"), reason="set RUN_DB_TESTS=1")

def test_row_counts():
    from src.database.connection import get_client
    from src.database.create_tables import read_processed
    client = get_client(readonly=True)
    for name in TABLES:
        assert client.query(f"SELECT count() FROM {name}").result_rows[0][0] == len(read_processed(name))
