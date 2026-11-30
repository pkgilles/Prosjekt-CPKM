# Prosjekt CPKM – Christina og Per Kristians Michelin-reise

Streamlit-app som viser Michelin-restaurantar vi har besøkt, på eit mørkt kart med
filter, utsnitt og statistikk.

## Leggje til ein restaurant

All data ligg i [`data/restaurants.csv`](data/restaurants.csv). Legg til ei ny rad:

| Kolonne | Forklaring |
|---|---|
| `Restaurant` | Namnet på restauranten (må vere unikt) |
| `By`, `Land` | Vert brukt i popup, landfilter og statistikk |
| `Stjerner` | Stjerner restauranten hadde **då vi åt der** (1–3), ikkje dagens Michelin-status |
| `Breddegrad`, `Lengdegrad` | Koordinatar (latitude, longitude) |
| `Besøk` | Kor mange gonger vi har ete der |
| `Sum stjerner` | Stjerner ved kvart besøk summert. **Fyllast inn for hand**, aldri rekn ut `Stjerner × Besøk`, for stjernetalet kan ha endra seg mellom besøka (t.d. Kontrast: 3) |
| `Besøksår` | Valfri. Til dømes `2023, 2025`. Talet på år må vere lik `Besøk`. Gir diagrammet «Besøk per år» |
| `Notat` | Valfri. Kort tekst som blir vist i popup |

Med eitt besøk må `Sum stjerner` vere lik `Stjerner`. Ver merksam på at namn kan vere
tvetydige (det finst fleire «La Scène» i Paris), så sjekk at du har rett stad før du
hentar koordinatar.

## Køyre lokalt

```bash
pip install -r requirements.txt
streamlit run Prosjekt_CPKM.py
```

## Testar

```bash
pip install -r requirements-dev.txt
pytest
```

Testane sjekkar at dataa er gyldige (ingen dublettar, rimelege koordinatar og
stjernesummar) og at appen startar og filtrerer utan feil. Same testar køyrer på GitHub
for kvar pull request (`.github/workflows/ci.yml`).

## Kart

Kartet bruker Esri World Dark Gray, som ikkje krev API-nøkkel. CARTO sine kart
(`dark_matter`) krev no ein nøkkel og gav «API KEY REQUIRED»-vassmerke. Om det mørke
kartet skulle slutte å laste, kan ein byte til standardkartet (OpenStreetMap) med
kartlag-knappen oppe til høgre i kartet.
