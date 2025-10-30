
from typing import List, Dict, Any

def ant_risk(day: Dict[str, Any]) -> float:
    avg = ((day.get("tmax") or 0) + (day.get("tmin") or 0)) / 2
    warm = 68 <= avg <= 86
    wet = (day.get("rain_mm") or 0) >= 3
    return 70 if (warm and wet) else (40 if warm else 10)

def mosquito_risk(day: Dict[str, Any]) -> float:
    hot = (day.get("tmax") or 0) >= 75
    humid_proxy = (day.get("rain_mm") or 0) > 0
    return 80 if (hot and humid_proxy) else (30 if hot else 5)

def rodent_risk(day: Dict[str, Any]) -> float:
    cool_night = (day.get("tmin") or 0) <= 55
    wet = (day.get("rain_mm") or 0) >= 3
    return 65 if (cool_night and wet) else (25 if cool_night else 10)

RULES = {"ants": ant_risk, "mosquitoes": mosquito_risk, "rodents": rodent_risk}
DEFAULT_THRESHOLDS = {"ants":60, "mosquitoes":60, "rodents":55}

def rolling_scores(days: List[Dict[str, Any]], rule, window:int=3) -> List[Dict[str, Any]]:
    out = []
    for i in range(len(days)):
        w = days[i:i+window]
        if not w: continue
        score = sum(rule(d) for d in w) / len(w)
        out.append({"date": days[i]["date"], "score": round(score)})
    return out

def pick_top_action(city: str, pest: str, days: List[Dict[str, Any]], rule, threshold: int) -> Dict[str, Any]:
    scores = rolling_scores(days, rule)
    if not scores: return {}
    top = max(scores, key=lambda x: x["score"])
    if top["score"] >= threshold:
        return {"city": city, "pest": pest, **top}
    return {}
