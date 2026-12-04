from datetime import date

from src.modelle import (
    Modul,
    Modulstatus,
    Pruefungsart,
    Semester,
    Studiengang,
    Studierender
)



def test_bestandenes_modul() -> None:
    modul = Modul(
        "DLBDSOOFPP01",
        "Objektorientierte und funktionale Programmierung",
        5,
        Pruefungsart.PORTFOLIO
    )

    assert modul.status == Modulstatus.NICHT_BEGONNEN
    assert modul.pruefungsart == Pruefungsart.PORTFOLIO
    assert modul.pruefungsleistung is None

    modul.in_bearbeitung_setzen()
    assert modul.status == Modulstatus.IN_BEARBEITUNG

    modul.pruefungsergebnis_erfassen(
        2.3,
        date(2026, 11, 21)
    )

    assert modul.status == Modulstatus.BESTANDEN
    assert modul.pruefungsleistung is not None
    assert modul.pruefungsleistung.bestanden()


def test_nicht_bestandenes_modul() -> None:
    modul = Modul(
        "TEST01",
        "Testmodul",
        5,
        Pruefungsart.KLAUSUR
    )

    modul.pruefungsergebnis_erfassen(
        5.0,
        date(2026, 11, 21)
    )

    assert modul.status == Modulstatus.NICHT_BESTANDEN
    assert modul.pruefungsleistung is not None
    assert not modul.pruefungsleistung.bestanden()


def test_ungueltige_note() -> None:
    modul = Modul(
        "TEST02",
        "Testmodul",
        5,
        Pruefungsart.ADVANCED_WORKBOOK
    )

    try:
        modul.pruefungsergebnis_erfassen(
            6.0,
            date(2026, 11, 21)
        )
    except ValueError as fehler:
        assert "zwischen 1,0 und 5,0" in str(fehler)
    else:
        raise AssertionError(
            "Eine ungültige Note wurde nicht abgewiesen."
        )

def test_semester_ects() -> None:
    modul_bestanden = Modul(
        "MOD01",
        "Bestandenes Modul",
        5,
        Pruefungsart.KLAUSUR
    )

    modul_offen = Modul(
        "MOD02",
        "Offenes Modul",
        10,
        Pruefungsart.PORTFOLIO
    )

    modul_bestanden.pruefungsergebnis_erfassen(
        2.3,
        date(2026, 11, 21)
    )

    semester = Semester(1)
    semester.modul_hinzufuegen(modul_bestanden)
    semester.modul_hinzufuegen(modul_offen)

    assert len(semester.module) == 2
    assert semester.berechne_semester_ects() == 5
    assert modul_bestanden.semester == semester
    assert modul_offen.semester == semester


def test_modul_nur_in_einem_semester() -> None:
    modul = Modul(
        "MOD03",
        "Eindeutig zugeordnetes Modul",
        5,
        Pruefungsart.ADVANCED_WORKBOOK
    )

    semester_1 = Semester(1)
    semester_2 = Semester(2)

    semester_1.modul_hinzufuegen(modul)

    try:
        semester_2.modul_hinzufuegen(modul)
    except ValueError as fehler:
        assert "bereits einem Semester" in str(fehler)
    else:
        raise AssertionError(
            "Das Modul konnte zwei Semestern zugeordnet werden."
        )

def test_studiengang_berechnungen() -> None:
    modul_1 = Modul(
        "MOD01",
        "Erstes Modul",
        5,
        Pruefungsart.KLAUSUR
    )

    modul_2 = Modul(
        "MOD02",
        "Zweites Modul",
        10,
        Pruefungsart.PORTFOLIO
    )

    modul_3 = Modul(
        "MOD03",
        "Noch offenes Modul",
        5,
        Pruefungsart.ADVANCED_WORKBOOK
    )

    modul_1.pruefungsergebnis_erfassen(
        2.0,
        date(2026, 10, 10)
    )

    modul_2.pruefungsergebnis_erfassen(
        3.0,
        date(2026, 11, 10)
    )

    semester_1 = Semester(1)
    semester_1.modul_hinzufuegen(modul_1)
    semester_1.modul_hinzufuegen(modul_2)

    semester_2 = Semester(2)
    semester_2.modul_hinzufuegen(modul_3)

    studiengang = Studiengang(
        "Cyber Security",
        180,
        36
    )

    studiengang.semester_hinzufuegen(semester_1)
    studiengang.semester_hinzufuegen(semester_2)

    assert len(studiengang.semester) == 2
    assert studiengang.berechne_erreichte_ects() == 15
    assert studiengang.berechne_notendurchschnitt() == 2.5
    assert studiengang.ermittle_beste_note() == 2.0
    assert studiengang.ermittle_letzte_note() == 3.0
    assert studiengang.notenziel_erreicht()


def test_studiengang_ohne_noten() -> None:
    studiengang = Studiengang(
        "Cyber Security",
        180,
        36
    )

    assert studiengang.berechne_erreichte_ects() == 0
    assert studiengang.berechne_notendurchschnitt() is None
    assert studiengang.ermittle_beste_note() is None
    assert studiengang.ermittle_letzte_note() is None
    assert not studiengang.notenziel_erreicht()

def test_studienmonat_berechnen() -> None:
    studiengang = Studiengang(
        "Cyber Security",
        180,
        36
    )

    studierender = Studierender(
        "Lukas Pilger",
        1234567,
        date(2026, 10, 15),
        studiengang
    )

    assert studierender.studienmonat_berechnen(
        date(2026, 10, 15)
    ) == 1

    assert studierender.studienmonat_berechnen(
        date(2026, 11, 14)
    ) == 1

    assert studierender.studienmonat_berechnen(
        date(2026, 11, 15)
    ) == 2

    assert studierender.studienmonat_berechnen(
        date(2027, 10, 15)
    ) == 13


def test_studierender_im_zeitplan() -> None:
    modul_1 = Modul(
        "MOD01",
        "Erstes Modul",
        5,
        Pruefungsart.KLAUSUR
    )

    modul_2 = Modul(
        "MOD02",
        "Zweites Modul",
        5,
        Pruefungsart.PORTFOLIO
    )

    modul_1.pruefungsergebnis_erfassen(
        2.0,
        date(2026, 10, 20)
    )

    modul_2.pruefungsergebnis_erfassen(
        2.5,
        date(2026, 11, 10)
    )

    semester = Semester(1)
    semester.modul_hinzufuegen(modul_1)
    semester.modul_hinzufuegen(modul_2)

    studiengang = Studiengang(
        "Cyber Security",
        180,
        36
    )

    studiengang.semester_hinzufuegen(semester)

    studierender = Studierender(
        "Lukas Pilger",
        1234567,
        date(2026, 10, 15),
        studiengang
    )

    assert studierender.im_zeitplan(
        date(2026, 11, 15)
    )


def test_studierender_nicht_im_zeitplan() -> None:
    studiengang = Studiengang(
        "Cyber Security",
        180,
        36
    )

    studierender = Studierender(
        "Lukas Pilger",
        1234567,
        date(2026, 10, 15),
        studiengang
    )

    assert not studierender.im_zeitplan(
        date(2026, 11, 15)
    )


def test_ects_bei_gemischten_modulstatus() -> None:
    bestanden = Modul("ECTS01", "Bestandenes Modul", 5, Pruefungsart.KLAUSUR)
    nicht_bestanden = Modul("ECTS02", "Nicht bestandenes Modul", 10, Pruefungsart.KLAUSUR)
    offen = Modul("ECTS03", "Offenes Modul", 5, Pruefungsart.PORTFOLIO)

    bestanden.pruefungsergebnis_erfassen(4.0, date(2026, 11, 20))
    nicht_bestanden.pruefungsergebnis_erfassen(5.0, date(2026, 11, 20))
    offen.in_bearbeitung_setzen()

    semester = Semester(1)
    semester.modul_hinzufuegen(bestanden)
    semester.modul_hinzufuegen(nicht_bestanden)
    semester.modul_hinzufuegen(offen)

    erreichte_ects = semester.berechne_semester_ects()
    assert erreichte_ects == 5, f"Erwartet: 5 ECTS, erhalten: {erreichte_ects}"

def test_notenkorrektur_aktualisiert_modulstatus() -> None:
    modul = Modul("NOTE01", "Testmodul", 5, Pruefungsart.KLAUSUR)
    pruefungsdatum = date(2026, 11, 20)

    semester = Semester(1)
    semester.modul_hinzufuegen(modul)

    modul.pruefungsergebnis_erfassen(5.0, pruefungsdatum)
    assert modul.status == Modulstatus.NICHT_BESTANDEN
    assert semester.berechne_semester_ects() == 0

    modul.pruefungsergebnis_aendern(4.0, pruefungsdatum)
    assert modul.status == Modulstatus.BESTANDEN
    assert semester.berechne_semester_ects() == 5

    modul.pruefungsergebnis_aendern(5.0, pruefungsdatum)
    assert modul.status == Modulstatus.NICHT_BESTANDEN
    assert semester.berechne_semester_ects() == 0



if __name__ == "__main__":
    test_bestandenes_modul()
    test_nicht_bestandenes_modul()
    test_ungueltige_note()
    test_semester_ects()
    test_modul_nur_in_einem_semester()
    test_studiengang_berechnungen()
    test_studiengang_ohne_noten()
    test_studienmonat_berechnen()
    test_studierender_im_zeitplan()
    test_studierender_nicht_im_zeitplan()
    test_ects_bei_gemischten_modulstatus()
    test_notenkorrektur_aktualisiert_modulstatus()

    print("Alle Modelltests wurden erfolgreich ausgeführt.")