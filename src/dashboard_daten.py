from dataclasses import dataclass

from src.modelle import Modulstatus, Pruefungsart


@dataclass
class KursDaten:
    """Daten für eine Zeile in der Modulliste."""

    modulcode: str
    bezeichnung: str
    erreichbare_ects: int
    status: Modulstatus
    pruefungsart: Pruefungsart
    note: float | None


@dataclass
class DashboardDaten:
    """Kennzahlen und Modulliste für die Benutzeroberfläche."""
    name: str
    matrikelnummer: int
    studiengang_bezeichnung: str
    erreichte_ects: int
    gesamt_ects: int
    studienmonat: int
    regelstudienzeit_in_monaten: int
    im_zeitplan: bool
    notendurchschnitt: float | None
    beste_note: float | None
    letzte_note: float | None
    kurse: list[KursDaten]