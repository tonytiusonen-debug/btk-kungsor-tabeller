# BTK Kungsör 2026/27

[Tabeller](https://tonytiusonen-debug.github.io/btk-kungsor-tabeller/) · [Division 3](https://sbtfeventsott.stupaevents.com/events/417/1168/2/7/7) · [Division 5](https://sbtfeventsott.stupaevents.com/events/482/1060/2/7/7)

GitHub Actions kör .github/workflows/kvall.yml varje kväll kl. 20.15 UTC. Det motsvarar 21.15 vintertid och 22.15 sommartid i Sverige. GitHub kan fördröja körningen. Efter den 30 juni 2027 behöver serievalet uppdateras för nästa säsong.

Arbetsflödet läser Pingisarenans tabeller i Chrome. Det använder kontroll- och visningsfunktionerna i tabell.py. Kör arbetsflödet via Actions för att kontrollera resultaten manuellt. Om man kör tabell.py separat används den äldre testkällan Minpingis.

Vid fel behålls föregående tabeller. Se körningsloggen i Actions. GitHub Pages visar docs/div3.html, docs/div5.html och den mindre tabellen docs/start.html. Datumet ändras när tabellens innehåll ändras. Kontrollera schemat om GitHub har pausat arbetsflödet efter inaktivitet.
