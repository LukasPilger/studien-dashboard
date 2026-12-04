from datetime import date

from src.controller import DashboardController
from src.gui import DashboardGUI
from src.json_speicher import JsonSpeicher
from src.modelle import Modul, Pruefungsart, Semester, Studiengang, Studierender


if __name__ == "__main__":
    heute = date.today()
    studiengang = Studiengang("Cyber Security", 180, 36)
    semester = Semester(1)
    studiengang.semester_hinzufuegen(semester)

    bestanden = Modul("TEST01", "Beispielmodul A", 5, Pruefungsart.KLAUSUR)
    bestanden.pruefungsergebnis_erfassen(2.0, heute)

    offen = Modul("TEST02", "Beispielmodul B", 10, Pruefungsart.PORTFOLIO)
    offen.in_bearbeitung_setzen()

    semester.modul_hinzufuegen(bestanden)
    semester.modul_hinzufuegen(offen)

    studierender = Studierender("Testperson", 1, heute, studiengang)
    controller = DashboardController(
        studierender, JsonSpeicher("nicht_verwendet.json")
    )
    DashboardGUI(controller).starten()