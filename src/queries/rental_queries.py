from src.queries.base import run, cap

def get_top_rental_yields(limit: int = 10):
    """Communities ranked by reported GROSS rental yield."""
    return run("SELECT name, yield_pct, price_median, contracts_used, ready_sales_used "
               "FROM yields_by_community ORDER BY yield_pct DESC LIMIT {l:UInt32}", l=cap(limit))

def get_rents(limit: int = 10, names: list[str] | None = None):
    """Median annual rent (AED) by community, highest first, or for the named communities."""
    where = "WHERE lower(name) IN {names:Array(String)} " if names else "WHERE contracts >= 100 "
    return run(f"SELECT name, rent_median, contracts, yield_pct FROM rents_by_community {where}"
               "ORDER BY rent_median DESC LIMIT {l:UInt32}",
               l=cap(limit), names=[n.lower() for n in names or []])
