from src.queries.base import run, cap

COLS = "name, price_median, psf_median, price_yoy, psf_yoy, rent_median, yield_pct, n, n_rents, quality"
METRICS = {"price_median", "psf_median", "psf_yoy", "price_yoy", "n"}

def compare_communities(names: list[str]):
    """Current statistics for one or more communities (use English names)."""
    return run(f"SELECT {COLS} FROM communities WHERE lower(name) IN {{names:Array(String)}}",
               names=[n.lower() for n in names[:5]])

def get_community_history(names: list[str]):
    """Yearly price history for communities."""
    return run("SELECT community, year, price_median, psf_median, n FROM community_yearly "
               "WHERE lower(community) IN {names:Array(String)} AND year >= 2021 "
               "ORDER BY community, year", names=[n.lower() for n in names[:5]])

def get_community_by_bedrooms(names: list[str]):
    """Price, rent and gross yield by bedroom count for communities."""
    return run("SELECT community, label, price_median, psf_median, rent_median, yield_pct, n, quality "
               "FROM community_bedrooms WHERE lower(community) IN {names:Array(String)}",
               names=[n.lower() for n in names[:5]])

def rank_communities(metric: str = "price_median", limit: int = 10, ascending: bool = False):
    """Rank communities by price_median, psf_median, price_yoy, psf_yoy (growth) or n (sales), among communities with 100+ sales. Use psf_yoy for price growth; price_yoy is affected by unit mix."""
    if metric not in METRICS:
        raise ValueError(f"metric must be one of {sorted(METRICS)}")
    order = "ASC" if ascending else "DESC"
    return run(f"SELECT {COLS} FROM communities WHERE quality = 'ok' AND n >= 100 AND {metric} IS NOT NULL "
               f"ORDER BY {metric} {order} LIMIT {{l:UInt32}}", l=cap(limit))

# ---- dashboard queries (not exposed to the LLM) ----
SORTS = {"name", "price_median", "psf_median", "price_yoy", "psf_yoy", "rent_median", "yield_pct", "n"}

def list_communities(sort: str = "price_median", descending: bool = True, search: str = "", limit: int = 200):
    if sort not in SORTS:
        raise ValueError(f"sort must be one of {sorted(SORTS)}")
    order = "DESC" if descending else "ASC"
    return run(f"SELECT {COLS}, offplan_share, top_area FROM communities "
               "WHERE {s:String} = '' OR positionCaseInsensitive(name, {s:String}) > 0 "
               f"ORDER BY {sort} {order} NULLS LAST LIMIT {{l:UInt32}}", s=search, l=max(1, min(int(limit), 300)))

def community_series(name: str):
    """Everything the detail panel needs for one community."""
    yearly = run("SELECT year, price_median, psf_median, n FROM community_yearly "
                 "WHERE lower(community) = {n:String} ORDER BY year", n=name.lower())
    monthly = run("SELECT month, price, median AS psf_median, n_sales FROM community_monthly "
                  "WHERE lower(community) = {n:String} ORDER BY month", n=name.lower())
    beds = run("SELECT label, price_median, psf_median, sqft_median, rent_median, yield_pct, n, quality "
               "FROM community_bedrooms WHERE lower(community) = {n:String} ORDER BY n DESC", n=name.lower())
    current = run(f"SELECT {COLS}, offplan_share, top_area FROM communities WHERE lower(name) = {{n:String}}",
                  n=name.lower())
    return {"current": current[0] if current else None, "yearly": yearly, "monthly": monthly, "bedrooms": beds}
