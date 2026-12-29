import pytest
from src.ai.aliases import normalize
from src.ai.llm import language_of
from src.queries import base, community_queries

def test_alias():
    assert normalize("JVC") == "Jumeirah Village Circle"
    assert normalize("دبي مارينا") == "Dubai Marina"

def test_language():
    assert language_of("قارنلي بين JVC ودبي مارينا") == "Arabic"
    assert language_of("Compare JVC") == "English"

def test_limit_and_metric_guard():
    assert base.cap(999) == 50
    with pytest.raises(ValueError):
        community_queries.rank_communities("name; DROP TABLE x")
