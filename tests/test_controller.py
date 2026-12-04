from datetime import date

from src.controller import DashboardController
from src.dashboard_daten import DashboardDaten
from src.modelle import Modul, Pruefungsart, Semester, Studiengang, Studierender
from pathlib import Path
from tempfile import TemporaryDirectory

from src.json_speicher import JsonSpeicher



def test_dashboard_daten_vor_und_nach_pruefung() -> None:
    heute = date.today()
    modul = Modul("TEST01", "Testmodul", 5, Pruefungsart.PORTFOLIO)
    semester = Semester(1)
    semester.modul_hinzufuegen(modul)

    studiengang = Studiengang("Teststudiengang", 180, 36)
    studiengang.semester_hinzufuegen(semester)
    studierender = Studierender("Testperson", 1, heute, studiengang)
    controller = DashboardController(
        studierender,
        JsonSpeicher("nicht_verwendet.json"),
    )

    daten = controller.dashboard_daten_ermitteln()

    assert isinstance(daten, DashboardDaten)
    assert daten.erreichte_ects == 0
    assert daten.notendurchschnitt is None
    assert daten.beste_note is None
    assert daten.letzte_note is None
    assert len(daten.kurse) == 1
    assert daten.kurse[0].pruefungsart == Pruefungsart.PORTFOLIO
    assert daten.kurse[0].note is None

    modul.pruefungsergebnis_erfassen(2.0, heute)
    daten = controller.dashboard_daten_ermitteln()

    assert daten.erreichte_ects == 5
    assert daten.notendurchschnitt == 2.0
    assert daten.beste_note == 2.0
    assert daten.letzte_note == 2.0
    assert daten.kurse[0].note == 2.0

def test_controller_modul_nur_einem_semester_zuordnen() -> None:
    studiengang = Studiengang("Teststudiengang", 180, 36)
    semester_1 = Semester(1)
    semester_2 = Semester(2)
    studiengang.semester_hinzufuegen(semester_1)
    studiengang.semester_hinzufuegen(semester_2)

    studierender = Studierender("Testperson", 1, date.today(), studiengang)
    controller = DashboardController(
        studierender,
        JsonSpeicher("nicht_verwendet.json"),
    )
    modul = Modul("TEST02", "Testmodul", 5, Pruefungsart.KLAUSUR)

    controller.modul_hinzufuegen(semester_1, modul)

    try:
        controller.modul_hinzufuegen(semester_2, modul)
    except ValueError as fehler:
        assert "bereits einem Semester" in str(fehler)
    else:
        raise AssertionError("Das Modul wurde zwei Semestern zugeordnet.")

    assert modul.semester is semester_1
    assert modul in semester_1.module
    assert modul not in semester_2.module

def test_controller_daten_speichern_und_laden() -> None:
    studiengang = Studiengang("Teststudiengang", 180, 36)
    semester = Semester(1)
    studiengang.semester_hinzufuegen(semester)
    studierender = Studierender("Testperson", 1, date.today(), studiengang)

    with TemporaryDirectory() as ordner:
        dateipfad = Path(ordner) / "studiendaten.json"
        controller = DashboardController(studierender, JsonSpeicher(dateipfad))

        modul = Modul("TEST03", "Gespeichertes Modul", 5, Pruefungsart.KLAUSUR)
        controller.modul_hinzufuegen(semester, modul)
        controller.daten_speichern()
        assert dateipfad.is_file()

        weiteres_modul = Modul("TEST04", "Ungespeichertes Modul", 5, Pruefungsart.PORTFOLIO)
        controller.modul_hinzufuegen(semester, weiteres_modul)
        assert len(controller.dashboard_daten_ermitteln().kurse) == 2

        controller.daten_laden()
        daten = controller.dashboard_daten_ermitteln()
        assert [kurs.modulcode for kurs in daten.kurse] == ["TEST03"]

def test_controller_pruefungsergebnis_erfassen_und_aendern() -> None:
    heute = date.today()
    studiengang = Studiengang("Teststudiengang", 180, 36)
    semester = Semester(1)
    studiengang.semester_hinzufuegen(semester)
    studierender = Studierender("Testperson", 1, heute, studiengang)
    controller = DashboardController(
        studierender, JsonSpeicher("nicht_verwendet.json")
    )

    modul = Modul("TEST05", "Testmodul", 5, Pruefungsart.KLAUSUR)
    controller.modul_hinzufuegen(semester, modul)

    controller.pruefungsergebnis_erfassen(modul, 5.0, heute)
    daten = controller.dashboard_daten_ermitteln()
    assert daten.kurse[0].note == 5.0
    assert daten.erreichte_ects == 0

    controller.pruefungsergebnis_aendern(modul, 2.0, heute)
    daten = controller.dashboard_daten_ermitteln()
    assert daten.kurse[0].note == 2.0
    assert daten.erreichte_ects == 5


if __name__ == "__main__":
    test_dashboard_daten_vor_und_nach_pruefung()
    test_controller_modul_nur_einem_semester_zuordnen()
    test_controller_daten_speichern_und_laden()
    test_controller_pruefungsergebnis_erfassen_und_aendern() 
    print("Controller-Test erfolgreich ausgeführt.")