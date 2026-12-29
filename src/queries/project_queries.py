from src.queries.base import run, cap

def get_developer_statistics(limit: int = 10, developer: str = ""):
    """Developers ranked by number of registered projects, optionally filtered by name."""
    return run("SELECT name, n_projects, units, n AS sales, price_median, psf_median, quality "
               "FROM developers WHERE positionCaseInsensitive(name, {d:String}) > 0 OR {d:String} = '' "
               "ORDER BY n_projects DESC LIMIT {l:UInt32}", d=developer, l=cap(limit))

def search_projects(project: str = "", developer: str = "", area: str = "", limit: int = 10):
    """Search registered projects by project, developer or area/community name (partial, English)."""
    return run("SELECT name, developer, status, completion, completion_date, total_units, area_name, "
               "community FROM projects WHERE "
               "({p:String} = '' OR positionCaseInsensitive(name, {p:String}) > 0) AND "
               "({d:String} = '' OR positionCaseInsensitive(ifNull(developer,''), {d:String}) > 0) AND "
               "({a:String} = '' OR positionCaseInsensitive(concat(ifNull(area_name,''),' ',"
               "ifNull(community,'')), {a:String}) > 0) ORDER BY completion DESC LIMIT {l:UInt32}",
               p=project, d=developer, a=area, l=cap(limit))
