#!/usr/bin/env python3
"""Leser Solberg SK sin bandy-iskalender (xlsx) og lager schedule.json.
Bruk: python3 parse_xlsx.py kalender.xlsx > schedule.json"""
import sys, re, json, datetime, openpyxl

DAYS = ["Mandag","Tirsdag","Onsdag","Torsdag","Fredag","Lørdag","Søndag"]
START = re.compile(r"^(is ?prep|vanning|publikum|trening|kamp|skøyteskole|skøytedisco|trenerkurs|sfo|barnehagedag|sammen om|internkamp|cup)", re.I)

def txt(v):
    if v is None: return ""
    if isinstance(v,(int,float)): v = str(int(v)) if float(v).is_integer() else str(v)
    return re.sub(r"\s+"," ",str(v)).strip()

def fillkey(c):
    f = c.fill
    if not f or not f.fill_type: return "none"
    col = f.fgColor
    if isinstance(col.rgb, str): return col.rgb
    return f"t{col.theme}:{round(col.tint or 0,2)}"

def category(lines):
    t = lines[0].lower(); allt = " ".join(lines).lower()
    if re.match(r"is ?prep|vanning", t): return "Isprep"
    if t.startswith("publikum"): return "Publikum"
    if "kamp" in t.split(" ")[0] or "miniturn" in t or "cup" in t: return "Kamp"
    if t.startswith("trening"): return "Trening"
    if "miniturn" in allt: return "Kamp"
    if teams(" ".join(lines)):
        rest = [l for l in lines[1:] if not l.lower().startswith("gard")]
        if any("solberg" in l.lower() for l in rest) and len(rest) >= 2: return "Kamp"
        return "Trening"
    return "Annet"

TEAM_WORDS = {"A-lag":r"A-lag","SMG":r"SMG","SMJ":r"SMJ","Damer":r"Dame(r|lag)","Rekrutt":r"Rekrutt","Junior":r"Junior","Gutt":r"Gutt(er)?","Elite":r"Elite","Pappabandy":r"Pappa","Old boys":r"Old ?boys"}
def teams(text):
    out = []
    for m in re.finditer(r"\b([GJ])\s?(20\d\d)((?:\s*[-/,]\s*(?:20)?\d\d\b)*)", text):
        letter, first = m.group(1), int(m.group(2))
        out.append(f"{letter}{first}")
        for y in re.findall(r"\d+", m.group(3) or ""):
            y = int(y); y = y + 2000 if y < 100 else y
            out.append(f"{letter}{y}")
    for name, pat in TEAM_WORDS.items():
        if re.search(r"(?<![A-Za-zæøå])"+pat+r"(?![a-zæøå])", text, re.I): out.append(name)
    return sorted(set(out))

def gard(text):
    m = re.findall(r"Gard\s*([\d][\d,/ og]*)", text)
    return ", ".join(x.strip(" ,") for x in m)

def parse_sheet(ws):
    events = []
    dates = {}
    for i in range(7):
        v = ws.cell(3, 3+3*i).value
        if isinstance(v, datetime.datetime): dates[i] = v.date()
    if len(dates) < 7: return events
    # time rows
    rows, hour, bort = [], None, None
    for r in range(5, ws.max_row+1):
        a, b = ws.cell(r,1).value, txt(ws.cell(r,2).value)
        if isinstance(a, str) and "BORTE" in a.upper(): bort = r; break
        if isinstance(a,(int,float)): hour = int(a)
        if hour is not None and re.match(r":\d\d", b):
            rows.append((r, hour*60 + int(b[1:])))
    if not rows: return events
    def hm(m): return f"{m//60:02d}:{m%60:02d}"
    lastend = rows[-1][1] + 15
    for i, d in dates.items():
        for rink, cols in (("Solbergbanen", (3+3*i, 4+3*i)), ("Lissos", (5+3*i,))):
            cur = None
            def close(endmin):
                if cur and cur["lines"]:
                    text = " ".join(cur["lines"])
                    end = endmin
                    dur = re.search(r"(\d+)\s*min", cur["lines"][0])
                    if dur and cur["start"] + int(dur.group(1)) <= endmin:
                        end = cur["start"] + int(dur.group(1))
                    else:  # ingen varighet oppgitt: sett et tak så tomme ruter ikke strekker blokka
                        cat = category(cur["lines"])
                        cap = {"Kamp": 120, "Trening": 90}.get(cat, 999 if endmin != lastend else 60)
                        if "cup" in text.lower(): cap = 999
                        end = min(endmin, cur["start"] + cap)
                    events.append({"date": d.isoformat(), "day": DAYS[i], "rink": rink,
                        "start": hm(cur["start"]), "end": hm(end),
                        "title": cur["lines"][0], "details": cur["lines"][1:],
                        "category": category(cur["lines"]), "teams": teams(text), "gard": gard(text)})
            for idx,(r, m) in enumerate(rows):
                t = " ".join(x for x in (txt(ws.cell(r,c).value) for c in cols) if x)
                if not t: continue
                if cur is not None and re.match(r"og\s", t):
                    cur["lines"].append(t); continue
                if cur is None or START.match(t) or category([cur["lines"][0]]) in ("Isprep","Publikum"):
                    close(m); cur = {"start": m, "lines": [t]}
                else:
                    cur["lines"].append(t)
            close(lastend)
    if bort:
        prev = {}
        for r in range(bort+1, ws.max_row+1):
            for i, d in dates.items():
                for c in range(3+3*i, 6+3*i):
                    t = txt(ws.cell(r,c).value)
                    if not t: continue
                    p = prev.get(c)
                    if p and p[0] == r-1 and ":" not in t and (":" not in p[1]["title"] or p[1]["title"].endswith(":")):
                        p[1]["title"] = (p[1]["title"] + " " + t) if p[1]["title"].endswith(":") else (p[1]["title"] + " : " + t)
                        p[1]["teams"] = teams(p[1]["title"]); prev[c] = (r, p[1]); continue
                    e = {"date": d.isoformat(), "day": DAYS[i], "rink": "Borte",
                        "start": "", "end": "", "title": t, "details": [],
                        "category": "Bortekamp", "teams": teams(t), "gard": ""}
                    events.append(e); prev[c] = (r, e)
    return events

def main(path):
    wb = openpyxl.load_workbook(path, data_only=True)
    ev = []
    for ws in wb.worksheets:
        if ws.sheet_state != "visible": continue
        ev += parse_sheet(ws)
    ev.sort(key=lambda e: (e["date"], e["rink"], e["start"] or "99"))
    merged = []
    for e in ev:  # slå sammen like blokker som følger rett etter hverandre (f.eks. PUBLIKUM time for time)
        p = merged[-1] if merged else None
        if p and e["start"] and p["date"] == e["date"] and p["rink"] == e["rink"] and p["end"] == e["start"] \
           and p["category"] == e["category"] and p["title"].rstrip(". ").upper().replace(" ","") == e["title"].rstrip(". ").upper().replace(" ","") and p["details"] == e["details"]:
            p["end"] = e["end"]; continue
        merged.append(e)
    ev = sorted(merged, key=lambda e: (e["date"], e["start"] or "99", e["rink"]))
    evs = ev
    json.dump({"generated": datetime.datetime.now().isoformat(timespec="minutes"),
               "source": path.split("/")[-1], "events": ev}, sys.stdout, ensure_ascii=False, separators=(",",":"))

if __name__ == "__main__": main(sys.argv[1])
