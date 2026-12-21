# BTK Kungsör 2026/27

Kvällskontrollen läser Minpingis och räknar matchkvoten från lagresultaten. Om källan ligger efter behålls föregående tabell. Setkvoten utgår vid nya resultat eftersom den saknas hos Minpingis. Programmet sparar ändringar i docs. En körning kräver varken AI eller inloggning på klubbens hemsida. Den arbetar med offentliga tabeller och uppdaterar inga matchreferat.

GitHub Pages behöver ha GitHub Actions som källa. Kör arbetsflödet manuellt efter aktivering och kontrollera att båda serierna läses. Körningen är schemalagd 20.15 UTC, vilket blir 21.15 vintertid och 22.15 sommartid i Sverige. Räkna med att GitHub kan fördröja körningar. Stäng av arbetsflödet efter juni 2027. Vid fel behålls senast godkända siffror för berörd serie och körningen markeras röd. Granska rättelser och ändringar av lag manuellt.

Försök först på en dold sida i KlubbenOnline. Använd en iframe till div3.html eller div5.html och start.html för den mindre tabellen. Kontrollera att den visas även på mobil innan de nuvarande tabellerna byts ut.

För lokalt test med Python 3.12 i projektmappen

```
python test.py
python tabell.py
```

Öppna docs/index.html. Startvärdena kommer från klubbens tabeller den 21 december 2026.
