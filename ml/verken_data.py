from pathlib import Path

import pandas as pd

DATA_MAP = Path(__file__).resolve().parent.parent / "data"


def lees_cijfers(tekst):
    """Zet 'Statistiek:8;Wiskunde:6.5' om naar {'Statistiek': 8.0, 'Wiskunde': 6.5}."""
    return {
        deel.split(":")[0]: float(deel.split(":")[1])
        for deel in tekst.split(";")
    }


def titel(tekst):
    print()
    print("=" * 60)
    print(tekst)
    print("=" * 60)


studenten = pd.read_csv(DATA_MAP / "studenten.csv")
keuzevakken = pd.read_csv(DATA_MAP / "keuzevakken.csv")
historie = pd.read_csv(DATA_MAP / "keuzes_historie.csv")

studenten["cijfers"] = studenten["vak_cijfers"].apply(lees_cijfers)
studenten["aantal_vakken"] = studenten["cijfers"].apply(len)
studenten["aantal_interesses"] = studenten["interesse"].str.split(";").apply(len)

titel("1. Basis")
print("Aantal studenten:", len(studenten))
print("Aantal keuzevakken:", studenten["gekozen_vak"].nunique())
print("Lege waarden:", int(studenten.isna().sum().sum()))
print()
print(studenten["opleiding"].value_counts())

titel("2. Aantal behaalde vakken per student")
print(studenten["aantal_vakken"].value_counts().sort_index())
weinig = (studenten["aantal_vakken"] < 3).sum()
print(f"\nMinder dan 3 vakken: {weinig} studenten ({weinig / len(studenten):.1%})")

titel("3. Populariteit van keuzevakken")
print(studenten["gekozen_vak"].value_counts())

top3 = studenten["gekozen_vak"].value_counts().head(3)
print(f"\nDe 3 populairste vakken dekken {top3.sum() / len(studenten):.1%} van alle keuzes.")
print("Dit is de basislijn: dit moet het KNN-model verslaan.")

titel("4. Tevredenheid (1 tot 5)")
print(studenten["tevredenheid"].value_counts().sort_index())
print("Gemiddeld:", round(studenten["tevredenheid"].mean(), 2))

titel("5. Historie: keuzes per semester")
print("Aantal rijen:", len(historie))
print(pd.crosstab(historie["gekozen_vak"], historie["semester"]))

titel("6. Het nieuwe vak 'AI en ethiek'")
ai = historie[historie["gekozen_vak"] == "AI en ethiek"]
print(ai["semester"].value_counts().sort_index())