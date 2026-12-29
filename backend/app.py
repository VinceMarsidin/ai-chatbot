"""Flask-backend van de AdeKUS keuzevakken-chatbot.

Starten (vanuit de hoofdmap): python backend/app.py
"""
import sys
from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory

HOOFDMAP = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HOOFDMAP / "ml"))  # zodat we recommend.py kunnen importeren

from database import STANDAARD_PAD, bewaar_advies, maak_database  # noqa: E402
from recommend import (  # noqa: E402
    BASISVAKKEN, INTERESSES, KeuzevakModel, geef_advies, laad_breed, laad_keuzevakken,
)


def controleer_invoer(data, keuzevak_namen):
    """Controleert de invoer. Geeft (profiel, eerder_gekozen, fouten) terug."""
    if not isinstance(data, dict):
        return None, None, ["Stuur een JSON-object."]

    fouten = []
    opleidingen = ["Bedrijfskunde", "Economie", "Informatica"]

    opleiding = data.get("opleiding")
    if opleiding not in opleidingen:
        fouten.append("opleiding moet een van deze zijn: " + ", ".join(opleidingen))

    vakken = data.get("vakken")
    if not isinstance(vakken, list):
        fouten.append("vakken moet een lijst zijn (mag leeg zijn).")
        vakken = []
    gezien = set()
    for item in vakken:
        if not isinstance(item, dict) or item.get("naam") not in BASISVAKKEN:
            fouten.append("Elk vak moet een bekende 'naam' hebben.")
            continue
        naam, cijfer = item["naam"], item.get("cijfer")
        if naam in gezien:
            fouten.append(f"{naam} staat er dubbel in.")
        gezien.add(naam)
        # bool telt in Python als int, daarom apart uitsluiten
        if isinstance(cijfer, bool) or not isinstance(cijfer, (int, float)) or not 1 <= cijfer <= 10:
            fouten.append(f"Het cijfer van {naam} moet een getal van 1 tot 10 zijn.")

    interesses = data.get("interesses")
    if (not isinstance(interesses, list) or not 1 <= len(interesses) <= 3
            or any(i not in INTERESSES for i in interesses)
            or len(set(interesses)) != len(interesses)):
        fouten.append("Kies 1 tot 3 verschillende interesses uit: " + ", ".join(INTERESSES))

    eerder = data.get("eerder_gekozen", [])
    if not isinstance(eerder, list) or any(
            not isinstance(v, str) or v not in keuzevak_namen for v in eerder):
        fouten.append("eerder_gekozen moet een lijst met bekende keuzevakken zijn.")

    if fouten:
        return None, None, fouten
    profiel = {"opleiding": opleiding, "vakken": vakken, "interesses": interesses}
    return profiel, eerder, []


def maak_app(db_pad=STANDAARD_PAD):
    app = Flask(__name__)
    maak_database(db_pad)

    # Het model wordt 1 keer getraind bij het starten, niet bij elke aanvraag.
    model = KeuzevakModel(k=5).fit(laad_breed())
    keuzevakken = laad_keuzevakken()

    @app.get("/")
    def home():
        return send_from_directory(HOOFDMAP / "frontend", "index.html")

    @app.get("/<any('script.js', 'style.css'):bestand>")
    def frontend_bestand(bestand):
        return send_from_directory(HOOFDMAP / "frontend", bestand)

    @app.get("/api/opties")
    def opties():
        return jsonify(
            opleidingen=list(model.opleidingen),
            basisvakken=BASISVAKKEN,
            interesses=INTERESSES,
            keuzevakken=list(keuzevakken.index),
        )

    @app.post("/api/advies")
    def advies():
        data = request.get_json(silent=True)
        profiel, eerder, fouten = controleer_invoer(data, set(keuzevakken.index))
        if fouten:
            return jsonify(fouten=fouten), 400
        antwoord = geef_advies(profiel, model, keuzevakken, eerder)
        bewaar_advies(db_pad, {**profiel, "eerder_gekozen": eerder}, antwoord)
        return jsonify(antwoord)

    return app


if __name__ == "__main__":
    maak_app().run(port=5000)
