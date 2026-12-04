import json
from datetime import date
from pathlib import Path

from src.modelle import (
    Modul,
    Modulstatus,
    Pruefungsart,
    Semester,
    Studiengang,
    Studierender
)


class JsonSpeicher:
    def __init__(self, dateipfad: str | Path) -> None:
        self._dateipfad = Path(dateipfad)

    @property
    def dateipfad(self) -> Path:
        return self._dateipfad

    def speichern(self, studierender: Studierender) -> None:
        daten = self._studierender_in_dict_umwandeln(
            studierender
        )

        self._dateipfad.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with self._dateipfad.open(
            "w",
            encoding="utf-8"
        ) as datei:
            json.dump(
                daten,
                datei,
                ensure_ascii=False,
                indent=4
            )

    def laden(self) -> Studierender:
        if not self._dateipfad.exists():
            raise FileNotFoundError(
                f"Die Datei '{self._dateipfad}' wurde nicht gefunden."
            )

        with self._dateipfad.open(
            "r",
            encoding="utf-8"
        ) as datei:
            daten = json.load(datei)

        return self._studierender_aus_dict_erstellen(daten)

    def _studierender_in_dict_umwandeln(
        self,
        studierender: Studierender
    ) -> dict:
        studiengang = studierender.studiengang

        semester_daten = []

        for semester in studiengang.semester:
            modul_daten = []

            for modul in semester.module:
                pruefungsleistung_daten = None

                if modul.pruefungsleistung is not None:
                    pruefungsleistung_daten = {
                        "note": modul.pruefungsleistung.note,
                        "datum": (
                            modul.pruefungsleistung.datum.isoformat()
                        )
                    }

                modul_daten.append(
                    {
                        "modulcode": modul.modulcode,
                        "bezeichnung": modul.bezeichnung,
                        "erreichbare_ects": (
                            modul.erreichbare_ects
                        ),
                        "status": modul.status.name,
                        "pruefungsart": modul.pruefungsart.name,
                        "pruefungsleistung": (
                            pruefungsleistung_daten
                        )
                    }
                )

            semester_daten.append(
                {
                    "nummer": semester.nummer,
                    "module": modul_daten
                }
            )

        return {
            "name": studierender.name,
            "matrikelnummer": studierender.matrikelnummer,
            "studienbeginn": (
                studierender.studienbeginn.isoformat()
            ),
            "studiengang": {
                "bezeichnung": studiengang.bezeichnung,
                "gesamt_ects": studiengang.gesamt_ects,
                "regelstudienzeit_in_monaten": (
                    studiengang.regelstudienzeit_in_monaten
                ),
                "zielnote": studiengang.zielnote,
                "semester": semester_daten
            }
        }

    def _studierender_aus_dict_erstellen(
        self,
        daten: dict
    ) -> Studierender:
        studiengang_daten = daten["studiengang"]

        studiengang = Studiengang(
            studiengang_daten["bezeichnung"],
            studiengang_daten["gesamt_ects"],
            studiengang_daten[
                "regelstudienzeit_in_monaten"
            ],
            studiengang_daten["zielnote"]
        )

        for semester_daten in studiengang_daten["semester"]:
            semester = Semester(
                semester_daten["nummer"]
            )

            for modul_daten in semester_daten["module"]:
                modul = Modul(
                    modul_daten["modulcode"],
                    modul_daten["bezeichnung"],
                    modul_daten["erreichbare_ects"],
                    Pruefungsart[
                        modul_daten["pruefungsart"]
                    ]
                )

                pruefungsleistung_daten = (
                    modul_daten["pruefungsleistung"]
                )

                if pruefungsleistung_daten is not None:
                    modul.pruefungsergebnis_erfassen(
                        pruefungsleistung_daten["note"],
                        date.fromisoformat(
                            pruefungsleistung_daten["datum"]
                        )
                    )
                elif (
                    modul_daten["status"]
                    == Modulstatus.IN_BEARBEITUNG.name
                ):
                    modul.in_bearbeitung_setzen()

                semester.modul_hinzufuegen(modul)

            studiengang.semester_hinzufuegen(semester)

        return Studierender(
            daten["name"],
            daten["matrikelnummer"],
            date.fromisoformat(daten["studienbeginn"]),
            studiengang
        )