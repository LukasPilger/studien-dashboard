from datetime import date
from pathlib import Path

from src.controller import DashboardController
from src.gui import DashboardGUI
from src.json_speicher import JsonSpeicher
from src.modelle import Modul, Pruefungsart, Semester, Studiengang, Studierender


class Application:
    def starten(self) -> None:
        projektordner = Path(__file__).resolve().parents[1]
        dateipfad = projektordner / "daten" / "studiendaten.json"
        speicher = JsonSpeicher(dateipfad)

        try:
            studierender = speicher.laden()
        except FileNotFoundError:
            studierender = self._beispieldaten_erstellen()

        controller = DashboardController(studierender, speicher)
        gui = DashboardGUI(controller)
        gui.starten()

    @staticmethod
    def _beispieldaten_erstellen() -> Studierender:
        studiengang = Studiengang("Cyber Security", 180, 36)
        semester = Semester(1)
        semester.modul_hinzufuegen(
            Modul("DEMO01", "Beispielmodul", 5, Pruefungsart.PORTFOLIO)
        )
        studiengang.semester_hinzufuegen(semester)
        return Studierender("Testperson", 1, date.today(), studiengang)