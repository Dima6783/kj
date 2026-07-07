import json
import os
from functools import lru_cache

LOCALES_DIR = os.path.join(os.path.dirname(__file__), "locales")
SUPPORTED = ("ru", "tr", "uk")
FALLBACK = "tr"


@lru_cache(maxsize=8)
def _load(lang: str) -> dict:
    lang = lang if lang in SUPPORTED else FALLBACK
    path = os.path.join(LOCALES_DIR, f"{lang}.json")
    if not os.path.exists(path):
        path = os.path.join(LOCALES_DIR, f"{FALLBACK}.json")
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def t(key: str, lang: str = FALLBACK) -> str:
    data = _load(lang)
    fallback_data = _load(FALLBACK)
    return data.get(key) or fallback_data.get(key) or key
