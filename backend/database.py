"""Slaat aanvragen en adviezen op in SQLite (zonder namen of studentnummers)."""
import json
import sqlite3
from contextlib import closing
from pathlib import Path

STANDAARD_PAD = Path(__file__).resolve().parent.parent / "database" / "chatbot.db"


def maak_database(pad):
    """Maakt de tabel aan als die nog niet bestaat."""
    Path(pad).parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(pad)) as con, con:
        con.execute(
            """CREATE TABLE IF NOT EXISTS adviezen (
                   id          INTEGER PRIMARY KEY AUTOINCREMENT,
                   tijdstip    TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                   type_advies TEXT NOT NULL,
                   profiel     TEXT NOT NULL,
                   antwoord    TEXT NOT NULL
               )"""
        )


def bewaar_advies(pad, profiel, antwoord):
    # De vraagtekens voorkomen SQL-injectie.
    with closing(sqlite3.connect(pad)) as con, con:
        con.execute(
            "INSERT INTO adviezen (type_advies, profiel, antwoord) VALUES (?, ?, ?)",
            (
                antwoord["type_advies"],
                json.dumps(profiel, ensure_ascii=False),
                json.dumps(antwoord, ensure_ascii=False),
            ),
        )
