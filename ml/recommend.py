"""KNN-aanbevelingssysteem voor keuzevakken (AdeKUS, educatief project)."""
from pathlib import Path

import pandas as pd
from sklearn.neighbors import NearestNeighbors
from sklearn.preprocessing import StandardScaler

DATA_MAP = Path(__file__).resolve().parent.parent / "data"

BASISVAKKEN = [
    "Bedrijfsrecht", "Boekhouden", "Inleiding Informatica", "Macro-economie",
    "Management", "Marketing", "Micro-economie", "Netwerken",
    "Programmeren", "Statistiek", "Wiskunde",
]
INTERESSES = ["data", "software", "bedrijfskunde", "gezondheid", "economie", "security"]
INTERESSE_KOLOMMEN = [f"interesse_{i}" for i in INTERESSES]
MIN_VAKKEN = 3  # minder dan dit = te weinig gegevens


def laad_breed():
    return pd.read_csv(DATA_MAP / "studenten_breed.csv")


def laad_keuzevakken():
    return pd.read_csv(DATA_MAP / "keuzevakken.csv").set_index("vak")


def profiel_naar_rij(profiel):
    """Zet een profiel (zoals de frontend dat stuurt) om naar één rij in breed formaat."""
    rij = {"opleiding": profiel["opleiding"]}
    for vak in BASISVAKKEN:
        rij[vak] = None
    for item in profiel["vakken"]:
        rij[item["naam"]] = float(item["cijfer"])
    for interesse in INTERESSES:
        rij[f"interesse_{interesse}"] = 1 if interesse in profiel["interesses"] else 0
    return pd.DataFrame([rij])


class KeuzevakModel:
    """Zoekt vergelijkbare studenten en telt hun keuzevakken."""

    def __init__(self, k=5):
        self.k = k

    def _features(self, df):
        opl = pd.get_dummies(df["opleiding"]).astype(float)
        opl = opl.reindex(columns=self.opleidingen, fill_value=0.0).add_prefix("opl_")
        cijfers = df[BASISVAKKEN].astype(float)
        behaald = cijfers.notna().astype(float).add_prefix("behaald_")
        cijfers = cijfers.fillna(self.gemiddelden)
        interesses = df[INTERESSE_KOLOMMEN].astype(float)
        return pd.concat(
            [opl.reset_index(drop=True), cijfers.reset_index(drop=True),
             interesses.reset_index(drop=True), behaald.reset_index(drop=True)],
            axis=1,
        )

    def fit(self, train):
        train = train.reset_index(drop=True)
        self.opleidingen = sorted(train["opleiding"].unique())
        self.gemiddelden = train[BASISVAKKEN].mean()
        X = self._features(train)
        self.scaler = StandardScaler().fit(X)
        self.nn = NearestNeighbors(n_neighbors=self.k).fit(self.scaler.transform(X))
        self.keuzes = train["gekozen_vak"].to_numpy()
        self.populair = train["gekozen_vak"].value_counts()
        return self

    def top3(self, df, uitsluiten=None):
        """Geeft per rij een lijst van maximaal 3 (vak, aantal_buren)."""
        X = self.scaler.transform(self._features(df))
        afstanden, buren = self.nn.kneighbors(X)
        resultaat = []
        for i, (dist, ix) in enumerate(zip(afstanden, buren)):
            verboden = set(uitsluiten[i]) if uitsluiten else set()
            punten, aantal = {}, {}
            for d, j in zip(dist, ix):
                vak = self.keuzes[j]
                if vak in verboden:
                    continue
                aantal[vak] = aantal.get(vak, 0) + 1
                punten[vak] = punten.get(vak, 0) + 1 + 0.01 / (1 + d)
            top = sorted(punten, key=punten.get, reverse=True)[:3]
            lijst = [(vak, aantal[vak]) for vak in top]
            for vak in self.populair.index:  # aanvullen als er minder dan 3 zijn
                if len(lijst) >= 3:
                    break
                if vak not in top and vak not in verboden:
                    lijst.append((vak, 0))
            resultaat.append(lijst)
        return resultaat


def maak_reden(vak, aantal, profiel, info, model):
    delen = []
    if aantal > 0:
        delen.append(f"{aantal} van de {model.k} meest vergelijkbare studenten kozen dit vak.")
    else:
        n = int(model.populair.get(vak, 0))
        delen.append(f"Dit vak is een populaire keuze (gekozen door {n} studenten in de data).")
    passend = set(info["passende_interesse"].split(";")) & set(profiel["interesses"])
    if passend:
        delen.append("Het past bij jouw interesse in " + " en ".join(sorted(passend)) + ".")
    voorkennis = info["voorkennis"].split(";")
    behaald = {v["naam"] for v in profiel["vakken"]}
    ontbreekt = [v for v in voorkennis if v not in behaald]
    if not ontbreekt:
        delen.append("Je hebt de handige voorkennis al behaald.")
    else:
        delen.append("Handige voorkennis die nog ontbreekt: " + ", ".join(ontbreekt) + ".")
    return " ".join(delen)


def algemeen_advies(model, keuzevakken, uitsluiten=()):
    lijst = []
    for vak in model.populair.index:
        if vak in uitsluiten:
            continue
        info = keuzevakken.loc[vak]
        lijst.append({
            "vak": vak,
            "reden": f"Populair keuzevak (gekozen door {int(model.populair[vak])} studenten in de data).",
            "beschrijving": info["beschrijving"],
            "niveau": info["niveau"],
            "materiaal": [],
        })
        if len(lijst) == 3:
            break
    return lijst


def geef_advies(profiel, model, keuzevakken, eerder_gekozen=()):
    """Hoofdfunctie: profiel erin, advies (zoals in het API-formaat) eruit."""
    # Geen behaalde vakken: dit is geen bestaande student, dus geen advies.
    if len(profiel["vakken"]) == 0:
        return {
            "genoeg_gegevens": False,
            "type_advies": "geen",
            "melding": (
                "Deze chatbot is alleen voor bestaande AdeKUS-studenten die al "
                "vakken hebben behaald. Heb je nog geen vakken behaald, "
                "neem dan contact op met een studieadviseur."
            ),
            "aanbevelingen": [],
        }
    # 1 of 2 vakken: te weinig gegevens, alleen een algemene lijst.
    if len(profiel["vakken"]) < MIN_VAKKEN:
        return {
            "genoeg_gegevens": False,
            "type_advies": "algemeen",
            "melding": "Te weinig gegevens voor een goed advies. Dit is geen persoonlijk advies.",
            "aanbevelingen": algemeen_advies(model, keuzevakken, eerder_gekozen),
        }
    # 3 of meer vakken: persoonlijk advies met KNN.
    rij = profiel_naar_rij(profiel)
    top = model.top3(rij, uitsluiten=[eerder_gekozen])[0]
    aanbevelingen = []
    for vak, aantal in top:
        info = keuzevakken.loc[vak]
        aanbevelingen.append({
            "vak": vak,
            "reden": maak_reden(vak, aantal, profiel, info, model),
            "beschrijving": info["beschrijving"],
            "niveau": info["niveau"],
            "materiaal": [],
        })
    return {
        "genoeg_gegevens": True,
        "type_advies": "persoonlijk",
        "melding": "Dit advies is geen officieel besluit.",
        "aanbevelingen": aanbevelingen,
    }