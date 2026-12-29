import inspect
from src.ai.aliases import normalize
from src.queries import market_queries as m, community_queries as c, rental_queries as r, project_queries as p
from src.rag.search import search_documents

FUNCTIONS = {f.__name__: f for f in [
    m.get_market_history, m.get_monthly_market_trend, m.get_market_by_bedrooms,
    c.compare_communities, c.get_community_history, c.get_community_by_bedrooms, c.rank_communities,
    r.get_top_rental_yields, r.get_rents,
    p.get_developer_statistics, p.search_projects, search_documents]}

TYPES = {"names": {"type": "array", "items": {"type": "string"}}, "limit": {"type": "integer"},
         "months": {"type": "integer"}, "ascending": {"type": "boolean"}}

def schema(fn):
    params = inspect.signature(fn).parameters
    return {"type": "function", "function": {
        "name": fn.__name__, "description": fn.__doc__,
        "parameters": {"type": "object",
                       "properties": {n: TYPES.get(n, {"type": "string"}) for n in params},
                       "required": [n for n, v in params.items() if v.default is v.empty]}}}

SCHEMAS = [schema(f) for f in FUNCTIONS.values()]

def call(name: str, args: dict):
    if name not in FUNCTIONS:
        return {"error": "unknown tool"}
    if args.get("names"):
        args["names"] = [normalize(n) for n in args["names"]]
    if args.get("area"):
        args["area"] = normalize(args["area"])
    try:
        return FUNCTIONS[name](**args)
    except (TypeError, ValueError) as e:
        return {"error": str(e)}
    except Exception:
        return {"error": "data source unavailable"}
