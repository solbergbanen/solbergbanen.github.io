# Solbergbanen – publikumsgåing, istider og vær

Nettsiden https://solbergbanen.github.io er en mobilvennlig side som viser treninger, kamper og bortekamper fra klubbens iskalender
(xlsx-fila på https://solbergsk.no/bandy/treningstider-kamper-bandy).

## Slik oppdateres den
GitHub Actions (`.github/workflows/update.yml`) kjører hver natt og ved hver push:
1. `scripts/fetch_xlsx.py` finner xlsx-lenken på klubbsiden og laster ned fila.
2. `scripts/parse_xlsx.py` gjør regnearket om til `site/schedule.json`.
3. `scripts/fetch_weather.py` lagrer et reservevarsel fra Yr i `site/weather.json`.
4. Mappa `site/` publiseres til GitHub Pages.

Forsiden (`site/index.html`) viser en 3D-modell av Solbergbanen og Lissos med været fra Yr for Solbergelva, hentet direkte fra MET når siden åpnes. Terminlista ligger i `site/terminliste.html`.

Vil du oppdatere med en gang: gå til **Actions → Oppdater terminliste og publiser → Run workflow**.

## Første gang
Settings → Pages → Source: **GitHub Actions**.
