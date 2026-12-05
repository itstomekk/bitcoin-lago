"""Live numbers from data/merchants.json, so page text never drifts from the map.

Texts use @@name@@ tokens; fill() swaps them for the current values. The weekly BTC Map refresh
rewrites data/merchants.json, then a rebuild picks the new numbers up with no manual edit.
"""
import collections
import datetime
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "merchants.json"


def stats(path=DATA):
    d = json.loads(Path(path).read_text(encoding="utf-8"))
    P = d["places"]
    today = datetime.date.fromisoformat(d["data_date"])
    years = collections.Counter()
    recent = 0
    for p in P:
        c = p.get("checked")
        years[c[:4] if c else "none"] += 1
        if c and (today - datetime.date.fromisoformat(c)).days <= 365:
            recent += 1
    cat = collections.Counter(p["category"] for p in P)
    return {
        "places": len(P),
        "date": d["data_date"],
        "ln": sum(1 for p in P if p.get("lightning") == "yes"),
        "onchain": sum(1 for p in P if p.get("onchain") == "yes"),
        "restaurants": cat["restaurant"],
        "cafes": cat["cafe"],
        "hotels": cat["hotel"],
        "checked_by_year": {k: years[k] for k in sorted(years, key=lambda k: (k == "none", k))},
        "checked_last_12m": recent,
    }


S = stats()


def fill(obj, s=None):
    """Replace @@token@@ in every string inside dicts, lists and tuples."""
    s = s or S
    if isinstance(obj, str):
        for k in ("places", "date", "ln", "onchain", "restaurants", "cafes", "hotels"):
            obj = obj.replace("@@%s@@" % k, str(s[k]))
        return obj
    if isinstance(obj, dict):
        return {k: fill(v, s) for k, v in obj.items()}
    if isinstance(obj, list):
        return [fill(v, s) for v in obj]
    if isinstance(obj, tuple):
        return tuple(fill(v, s) for v in obj)
    return obj
