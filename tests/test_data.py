import pandas as pd
from src.data.clean_data import clean_dataframe

def test_clean():
    df = pd.DataFrame({"Name": [" A ", " A "], "price_median": [-1, -1], "price_yoy": [-5, -5]})
    out = clean_dataframe(df)
    assert len(out) == 1 and out.name[0] == "A"
    assert pd.isna(out.price_median[0]) and out.price_yoy[0] == -5

def test_month_survives_second_clean():
    once = clean_dataframe(pd.DataFrame({"month": ["2026-01"]}))
    twice = clean_dataframe(pd.DataFrame({"month": once.month.dt.strftime("%Y-%m-%d")}))
    assert once.month.notna().all() and twice.month.notna().all()
