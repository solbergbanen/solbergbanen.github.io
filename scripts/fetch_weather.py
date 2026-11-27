#!/usr/bin/env python3
"""Lagrer et reservevarsel fra MET (Yr) for Solbergelva i site/weather.json.
Nettsiden henter været direkte fra MET; denne fila brukes bare hvis det feiler."""
import json, sys, urllib.request
URL = "https://api.met.no/weatherapi/locationforecast/2.0/compact?lat=59.7644&lon=10.0740"
req = urllib.request.Request(URL, headers={"User-Agent": "solberg-istider (github.com/solbergbanen/solbergbanen.github.io)"})
d = json.load(urllib.request.urlopen(req, timeout=30))
ts = []
for t in d["properties"]["timeseries"]:
    i = t["data"]["instant"]["details"]; n1 = t["data"].get("next_1_hours"); n = n1 or t["data"].get("next_6_hours") or {}
    ts.append([t["time"][:16], i.get("air_temperature"), i.get("wind_speed"), i.get("wind_from_direction"), i.get("cloud_area_fraction"),
               n.get("summary", {}).get("symbol_code"), n.get("details", {}).get("precipitation_amount"), 1 if n1 else 6])
json.dump({"updated": d["properties"]["meta"]["updated_at"], "source": "MET Norway Locationforecast 2.0 (Yr)", "ts": ts},
          open(sys.argv[1], "w"), separators=(",", ":"))
