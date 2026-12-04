from datetime import date
from tempfile import TemporaryDirectory
from pathlib import Path
import json

from src.json_speicher import JsonSpeicher
from src.modelle import (
    Modul,
    Modulstatus,
    Pruefungsart,
    Semester,
    Studiengang,
    Studierender
)


def test_speichern_und_laden() -> None:
    modul_bestanden = Modul(
        "DLBDSOOFPP01",
        "Objektorientierte und funktionale Programmierung",
        5,
        Pruefungsart.PORTFOLIO
    )

    modul_bestanden.pruefungsergebnis_erfassen(
        2.3,
        date(2026, 11, 21)
    )

    modul_in_bearbeitung = Modul(
        "TEST01",
        "Noch nicht abgeschlossenes Modul",
        10,
        Pruefungsart.KLAUSUR
    )

    modul_in_bearbeitung.in_bearbeitung_setzen()

    semester = Semester(1)
    semester.modul_hinzufuegen(modul_bestanden)
    semester.modul_hinzufuegen(modul_in_bearbeitung)

    studiengang = Studiengang(
        "Cyber Security",
        180,
        36,
        2.5
    )

    studiengang.semester_hinzufuegen(semester)

    studierender = Studierender(
        "Lukas Pilger",
        1234567,
        date(2026, 10, 15),
        studiengang
    )

    with TemporaryDirectory() as temp_ordner:
        dateipfad = Path(temp_ordner) / "studiendaten.json"

        speicher = JsonSpeicher(dateipfad)

        speicher.speichern(studierender)

        assert dateipfad.exists()

        geladener_studierender = speicher.laden()

        # Absichtlich einen Widerspruch in der temporären Testdatei erzeugen.
        daten = json.loads(dateipfad.read_text(encoding="utf-8"))
        erstes_modul = daten["studiengang"]["semester"][0]["module"][0]
        erstes_modul["status"] = Modulstatus.NICHT_BESTANDEN.name
        dateipfad.write_text(json.dumps(daten), encoding="utf-8")

        # Die Note 2.3 bleibt unverändert und muss den Status bestimmen.
        erneut_geladen = speicher.laden()
        studiengang_nach_laden = erneut_geladen.studiengang
        modul_nach_laden = studiengang_nach_laden.semester[0].module[0]

        assert modul_nach_laden.status == Modulstatus.BESTANDEN
        assert studiengang_nach_laden.berechne_erreichte_ects() == 5
        
    assert geladener_studierender.name == "Lukas Pilger"
    assert geladener_studierender.matrikelnummer == 1234567
    assert (
        geladener_studierender.studienbeginn
        == date(2026, 10, 15)
    )

    geladener_studiengang = (
        geladener_studierender.studiengang
    )

    assert geladener_studiengang.bezeichnung == "Cyber Security"
    assert geladener_studiengang.gesamt_ects == 180
    assert len(geladener_studiengang.semester) == 1

    geladenes_semester = geladener_studiengang.semester[0]

    assert len(geladenes_semester.module) == 2

    geladenes_modul_1 = geladenes_semester.module[0]
    geladenes_modul_2 = geladenes_semester.module[1]

    assert geladenes_modul_1.status == Modulstatus.BESTANDEN
    assert (
        geladenes_modul_1.pruefungsart
        == Pruefungsart.PORTFOLIO
    )
    assert geladenes_modul_1.pruefungsleistung is not None
    assert geladenes_modul_1.pruefungsleistung.note == 2.3

    assert (
        geladenes_modul_2.status
        == Modulstatus.IN_BEARBEITUNG
    )
    assert geladenes_modul_2.pruefungsleistung is None

    assert (
        geladener_studiengang.berechne_erreichte_ects()
        == 5
    )


def test_fehlende_datei() -> None:
    with TemporaryDirectory() as temp_ordner:
        dateipfad = Path(temp_ordner) / "fehlt.json"
        speicher = JsonSpeicher(dateipfad)

        try:
            speicher.laden()
        except FileNotFoundError as fehler:
            assert "wurde nicht gefunden" in str(fehler)
        else:
            raise AssertionError(
                "Eine fehlende Datei wurde nicht erkannt."
            )


if __name__ == "__main__":
    test_speichern_und_laden()
    test_fehlende_datei()

    print(
        "Alle Tests für den JsonSpeicher "
        "wurden erfolgreich ausgeführt."
    )