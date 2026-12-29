from src.queries.base import run

def get_market_history():
    """Yearly Dubai-wide median price, price per sqft and sales count."""
    return run("SELECT year, n, price_median, psf_median, value_total FROM market_yearly ORDER BY year")

def get_monthly_market_trend(months: int = 24):
    """Recent monthly Dubai-wide price per sqft and median price. The latest month may be partial."""
    return run("SELECT month, median AS psf_median, price AS price_median, n_sales FROM market_monthly "
               "ORDER BY month DESC LIMIT {m:UInt32}", m=max(1, min(int(months), 120)))

def get_market_by_bedrooms():
    """Dubai-wide price, rent and gross yield by bedroom count."""
    return run("SELECT label, price_median, psf_median, rent_median, yield_pct, n, quality "
               "FROM market_bedrooms")
