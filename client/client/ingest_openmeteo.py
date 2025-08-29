import requests
from datetime import datetime
from dateutil import tz
from .db import SessionLocal, WeatherObservation, init_db

OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"

def ingest_weather(lat: float, lon: float, timezone: str = "auto"):
    init_db()
    params = {
        "latitude": lat, "longitude": lon,
        "hourly": "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m",
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum",
        "timezone": timezone
    }
    r = requests.get(OPEN_METEO_URL, params=params, timeout=30)
    r.raise_for_status()
    data = r.json()
    s = SessionLocal()
    try:
        h = data.get("hourly", {})
        times = h.get("time", [])
        for i, t in enumerate(times):
            ts = datetime.fromisoformat(t.replace("Z", "+00:00")).astimezone(tz.UTC).replace(tzinfo=None)
            def save(metric, unit):
                vals = h.get(metric)
                if not vals: return
                val = vals[i]
                if val is None: return
                s.merge(WeatherObservation(ts=ts, source="open-meteo", lat=lat, lon=lon,
                                           metric=metric, value=float(val), unit=unit))
            save("temperature_2m", "°C"); save("relative_humidity_2m", "%")
            save("precipitation", "mm");   save("wind_speed_10m", "km/h")
        d = data.get("daily", {})
        dtimes = d.get("time", [])
        for i, t in enumerate(dtimes):
            ts = datetime.fromisoformat(t + "T00:00:00+00:00").astimezone(tz.UTC).replace(tzinfo=None)
            def save(metric, unit):
                vals = d.get(metric)
                if not vals: return
                val = vals[i]
                if val is None: return
                s.merge(WeatherObservation(ts=ts, source="open-meteo", lat=lat, lon=lon,
                                           metric=metric, value=float(val), unit=unit))
            save("temperature_2m_max", "°C"); save("temperature_2m_min", "°C"); save("precipitation_sum", "mm")
        s.commit()
        print("[weather] ingest OK")
    finally:
        s.close()
