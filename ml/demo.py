"""Probeer het model uit met een paar voorbeeldstudenten."""
import json

from recommend import KeuzevakModel, geef_advies, laad_breed, laad_keuzevakken

model = KeuzevakModel(k=5).fit(laad_breed())
keuzevakken = laad_keuzevakken()

sterk_data = {
    "opleiding": "Informatica",
    "vakken": [
        {"naam": "Statistiek", "cijfer": 8.5},
        {"naam": "Programmeren", "cijfer": 8.0},
        {"naam": "Wiskunde", "cijfer": 7.5},
    ],
    "interesses": ["data"],
}
bestaande_student_weinig_vakken = {
    "opleiding": "Economie",
    "vakken": [{"naam": "Statistiek", "cijfer": 6.5}],
    "interesses": ["economie"],
}
pas_ingeschreven = {
    "opleiding": "Economie",
    "vakken": [],
    "interesses": ["economie"],
}

for naam, profiel in [
    ("Student met sterke cijfers en interesse in data", sterk_data),
    ("Bestaande student met 1 behaald vak", bestaande_student_weinig_vakken),
    ("Pas ingeschreven student (0 vakken)", pas_ingeschreven),
]:
    print("=" * 60)
    print(naam)
    print("=" * 60)
    print(json.dumps(geef_advies(profiel, model, keuzevakken), indent=2, ensure_ascii=False))