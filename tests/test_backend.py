"""Tests voor de backend. Draaien: python -m unittest discover tests"""
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from app import maak_app  # noqa: E402

PROFIEL = {
    "opleiding": "Informatica",
    "vakken": [
        {"naam": "Statistiek", "cijfer": 8.5},
        {"naam": "Programmeren", "cijfer": 8},
        {"naam": "Wiskunde", "cijfer": 7.5},
    ],
    "interesses": ["data"],
}


class BackendTest(unittest.TestCase):
    def setUp(self):
        self.map = tempfile.TemporaryDirectory()
        self.db = Path(self.map.name) / "test.db"
        self.client = maak_app(self.db).test_client()

    def tearDown(self):
        self.map.cleanup()

    def vraag(self, **wijzigingen):
        return self.client.post("/api/advies", json={**PROFIEL, **wijzigingen})

    def aantal_rijen(self):
        with closing(sqlite3.connect(self.db)) as con:
            return con.execute("SELECT COUNT(*) FROM adviezen").fetchone()[0]

    def test_persoonlijk_advies_wordt_opgeslagen(self):
        antwoord = self.vraag()
        self.assertEqual(antwoord.status_code, 200)
        self.assertEqual(antwoord.json["type_advies"], "persoonlijk")
        self.assertEqual(len(antwoord.json["aanbevelingen"]), 3)
        self.assertEqual(self.aantal_rijen(), 1)

    def test_weinig_vakken_geeft_algemeen_advies(self):
        antwoord = self.vraag(vakken=PROFIEL["vakken"][:1])
        self.assertEqual(antwoord.json["type_advies"], "algemeen")

    def test_geen_vakken(self):
        self.assertEqual(self.vraag(vakken=[]).json["type_advies"], "geen")

    def test_eerder_gekozen_vak_komt_niet_terug(self):
        eerste = self.vraag().json["aanbevelingen"][0]["vak"]
        opnieuw = self.vraag(eerder_gekozen=[eerste]).json["aanbevelingen"]
        self.assertNotIn(eerste, [a["vak"] for a in opnieuw])

    def test_foute_invoer_geeft_400(self):
        foute = [
            {"opleiding": "Rechten"},
            {"vakken": [{"naam": "Statistiek", "cijfer": 11}]},
            {"vakken": [{"naam": "Statistiek", "cijfer": "8"}]},
            {"vakken": PROFIEL["vakken"][:1] * 3},
            {"interesses": []},
            {"eerder_gekozen": [["x"]]},
        ]
        for wijziging in foute:
            with self.subTest(wijziging=wijziging):
                self.assertEqual(self.vraag(**wijziging).status_code, 400)
        self.assertEqual(self.client.post("/api/advies", data="x").status_code, 400)
        self.assertEqual(self.aantal_rijen(), 0)

    def test_opties(self):
        self.assertIn("Informatica", self.client.get("/api/opties").json["opleidingen"])


if __name__ == "__main__":
    unittest.main()
