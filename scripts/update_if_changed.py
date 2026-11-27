#!/usr/bin/env python3
"""Bytter ut schedule.json bare hvis istidene faktisk er endret.
Bruk: python3 update_if_changed.py ny.json schedule.json"""
import json, sys
new = json.load(open(sys.argv[1]))
try:
    old = json.load(open(sys.argv[2]))
except Exception:
    old = {}
if old.get("events") != new["events"] or old.get("source") != new.get("source"):
    json.dump(new, open(sys.argv[2], "w"), ensure_ascii=False, separators=(",", ":"))
    print("Istidene er endret, oppdaterer", sys.argv[2])
else:
    print("Ingen endring i istidene")
