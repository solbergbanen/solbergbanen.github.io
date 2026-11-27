# Solbergbanen – publikumsgåing, istider og vær

Nettsiden https://solbergbanen.github.io er en mobilvennlig side som viser publikumsgåing, treninger, kamper og bortekamper fra klubbens iskalender
(xlsx-fila på https://solbergsk.no/bandy/treningstider-kamper-bandy).

## Slik oppdateres den
GitHub Actions (`.github/workflows/update.yml`) kjører hver time:
1. `scripts/fetch_xlsx.py` finner xlsx-lenken på klubbsiden og laster ned fila.
2. `scripts/parse_xlsx.py` gjør regnearket om til `schedule.json`, men fila byttes bare ut hvis istidene er endret.
3. `scripts/fetch_weather.py` lagrer et reservevarsel fra Yr i `weather.json` én gang i døgnet.
4. Endringene committes, og GitHub Pages publiserer på nytt av seg selv.

Forsiden (`index.html`) viser en 3D-modell av Solbergbanen og Lissos med været fra Yr for Solbergelva, hentet direkte fra MET når siden åpnes. Terminlista ligger i `terminliste.html`.

Vil du oppdatere med en gang: gå til **Actions → Oppdater terminliste og vær → Run workflow**.
