# API-formaat

Start de backend met `python backend/app.py`. Adres: http://127.0.0.1:5000

## GET /api/opties
Geeft `opleidingen`, `basisvakken`, `interesses` en `keuzevakken`. Gebruik dit om de keuzelijsten te vullen.

## POST /api/advies

```json
{
  "opleiding": "Informatica",
  "vakken": [
    {"naam": "Statistiek", "cijfer": 8.5},
    {"naam": "Programmeren", "cijfer": 8},
    {"naam": "Wiskunde", "cijfer": 7.5}
  ],
  "interesses": ["data"],
  "eerder_gekozen": []
}
```

`eerder_gekozen` is niet verplicht. Cijfers zijn getallen van 1 tot 10, interesses 1 tot 3.

Antwoord (200): `genoeg_gegevens`, `type_advies` (`persoonlijk`, `algemeen` of `geen`), `melding`
en `aanbevelingen` (maximaal 3, met `vak`, `reden`, `beschrijving`, `niveau`, `materiaal`).

Foute invoer (400): `{"fouten": ["..."]}`
