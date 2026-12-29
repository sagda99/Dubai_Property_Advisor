"""End-to-end check of tool choice and language: python -m tests.evaluate"""
from src.ai.llm import answer, language_of

CASES = [
    ("Which communities have the highest gross rental yields?", "get_top_rental_yields"),
    ("إيه المناطق في دبي اللي عندها أعلى عائد إيجاري؟", "get_top_rental_yields"),
    ("Compare JVC and Dubai Marina over the last five years.", "get_community_history"),
    ("قارنلي بين JVC ودبي مارينا من ناحية الأسعار.", "compare_communities"),
    ("What was Dubai's median price per square foot last year?", "get_market_history"),
    ("إيه متوسط سعر القدم المربع في دبي السنة اللي فاتت؟", "get_market_history"),
    ("Which developers have the most registered projects?", "get_developer_statistics"),
    ("أنهي المطورين عندهم أكبر عدد من المشاريع المسجلة؟", "get_developer_statistics"),
    ("How do studios compare with 1-bedroom apartments?", "get_market_by_bedrooms"),
    ("What is the completion percentage of Azizi Venice 14?", "search_projects"),
]

passed = 0
for question, tool in CASES:
    out = answer(question)
    ok = tool in [u["tool"] for u in out["tools_used"]] and language_of(out["answer"]) == language_of(question)
    passed += ok
    print("PASS" if ok else "FAIL", question, [u["tool"] for u in out["tools_used"]])
print(f"{passed}/{len(CASES)} passed. Also check the figures in each answer by hand.")
