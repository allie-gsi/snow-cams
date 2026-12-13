#!/usr/bin/env python3
"""Fetch public Idaho 511 / ITD road weather station readings for the Treasure Valley
and write a small weather.json for the snow cams page. No API key needed."""
import json, urllib.request, urllib.parse, datetime
from zoneinfo import ZoneInfo

STATIONS = {  # Idaho 511 station id -> short label
    "740": "Flying Wye (I-84)",
    "696": "Broadway (I-84)",
    "743": "Kuna-Meridian (I-84)",
    "577": "Nampa Northside (I-84)",
    "3073": "Caldwell (I-84)",
}
MT = ZoneInfo("America/Boise")

def fetch():
    q = {"columns": [{"data": None, "name": ""}], "order": [], "start": 0, "length": 100,
         "search": {"value": "D3"}}
    url = "https://511.idaho.gov/List/GetData/WeatherStations?" + urllib.parse.urlencode(
        {"query": json.dumps(q, separators=(",", ":")), "lang": "en"})
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        "Accept": "application/json, text/javascript, */*; q=0.01",
        "Accept-Language": "en-US,en;q=0.9",
        "Referer": "https://511.idaho.gov/list/weatherstations",
        "X-Requested-With": "XMLHttpRequest",
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)["data"]

def num(v):
    try:
        return round(float(v), 1)
    except (TypeError, ValueError):
        return None

def when(s):
    try:
        return datetime.datetime.strptime(s, "%b %d %Y, %I:%M %p").replace(tzinfo=MT).isoformat()
    except (TypeError, ValueError):
        return None

out = []
for s in fetch():
    sid = str(s.get("DT_RowId"))
    if sid in STATIONS:
        out.append({"id": sid, "name": STATIONS[sid], "air": num(s.get("airTemperature")),
                    "pave": num(s.get("surfaceTemperature")), "precip": s.get("precipitation"),
                    "surface": s.get("pavementCondition"), "time": when(s.get("lastUpdated"))})
out.sort(key=lambda x: list(STATIONS).index(x["id"]))
data = {"fetched": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "source": "Idaho 511 / ITD road weather stations", "stations": out}
with open("weather.json", "w") as f:
    json.dump(data, f, indent=1)
print(len(out), "stations")
