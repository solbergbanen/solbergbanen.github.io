#!/usr/bin/env python3
"""Finner xlsx-lenken på klubbens side og laster ned fila. Bruk: python3 fetch_xlsx.py ut.xlsx"""
import re, sys, urllib.request, urllib.parse
PAGE = "https://solbergsk.no/bandy/treningstider-kamper-bandy"
UA = {"User-Agent": "Mozilla/5.0 (solbergbanen.github.io)"}
html = urllib.request.urlopen(urllib.request.Request(PAGE, headers=UA), timeout=30).read().decode("utf-8", "replace")
links = re.findall(r'href="([^"]+\.xlsx?)"', html, re.I)
if not links: sys.exit("Fant ingen xlsx-lenke på " + PAGE)
url = urllib.parse.urljoin(PAGE, links[0].replace("&amp;", "&"))
url = urllib.parse.quote(url, safe=":/%?&=#+@")  # mellomrom i filnavn
print("Laster ned", url, file=sys.stderr)
data = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
open(sys.argv[1], "wb").write(data)
