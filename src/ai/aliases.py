ALIASES = {
    "jvc": "Jumeirah Village Circle", "جي في سي": "Jumeirah Village Circle",
    "قرية جميرا الدائرية": "Jumeirah Village Circle",
    "jvt": "Jumeirah Village Triangle",
    "دبي مارينا": "Dubai Marina", "مارينا": "Dubai Marina", "marina": "Dubai Marina",
    "الخليج التجاري": "Business Bay", "بزنس باي": "Business Bay",
    "نخلة جميرا": "Palm Jumeirah", "النخلة": "Palm Jumeirah",
}

def normalize(name: str) -> str:
    return ALIASES.get(name.strip().lower(), name.strip())
