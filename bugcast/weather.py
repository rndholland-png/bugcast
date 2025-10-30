
from typing import List, Dict, Any
import requests, time, random

OPEN_METEO_FORECAST = "https://api.open-meteo.com/v1/forecast"

def _offline_fallback(days: int) -> List[Dict[str, Any]]:
    out = []
    base_tmax, base_tmin = 82, 62
    for i in range(days):
        tmax = base_tmax + (i % 4) * 2 + random.uniform(-1.5, 1.5)
        tmin = base_tmin + (i % 3) * 1.5 + random.uniform(-1.0, 1.0)
        rain = 0.0 if i % 3 else random.choice([2.5, 3.2, 5.1])
        out.append({
            "date": f"demo-day-{i+1:02d}",
            "tmax": round(tmax,1),
            "tmin": round(tmin,1),
            "rain_mm": round(rain,1)
        })
    return out

def fetch_forecast(lat: float, lon: float, days: int = 7) -> List[Dict[str, Any]]:
    params = {
        "latitude": lat,
        "longitude": lon,
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum",
        "timezone": "auto",
        "forecast_days": min(days, 16)  # API max = 16
    }
    last_err = None
    for attempt in range(3):
        try:
            r = requests.get(OPEN_METEO_FORECAST, params=params, timeout=20)
            r.raise_for_status()
            daily = r.json().get("daily", {})
            dates = daily.get("time", [])
            tmax = daily.get("temperature_2m_max", [])
            tmin = daily.get("temperature_2m_min", [])
            rain = daily.get("precipitation_sum", [])
            out = []
            for i in range(min(len(dates), len(tmax), len(tmin), len(rain))):
                out.append({
                    "date": dates[i],
                    "tmax": float(tmax[i]),
                    "tmin": float(tmin[i]),
                    "rain_mm": float(rain[i])
                })
            if out:
                return out
            last_err = RuntimeError("Empty forecast payload")
        except Exception as e:
            last_err = e
            time.sleep(1.5 * (attempt + 1))
    print(f"⚠️ Using offline fallback weather due to error: {repr(last_err)}")
    return _offline_fallback(days)
