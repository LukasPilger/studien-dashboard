from __future__ import annotations
from datetime import date
from enum import Enum


class Modulstatus(Enum):
    NICHT_BEGONNEN = "nicht begonnen"
    IN_BEARBEITUNG = "in Bearbeitung"
    BESTANDEN = "bestanden"
    NICHT_BESTANDEN = "nicht bestanden"


class Pruefungsart(Enum):
    KLAUSUR = "Klausur"
    ADVANCED_WORKBOOK = "Advanced Workbook"
    PORTFOLIO = "Portfolio"


class Pruefungsleistung:
    def __init__(self, note: float, datum: date) -> None:
        if not 1.0 <= note <= 5.0:
            raise ValueError("Die Note muss zwischen 1,0 und 5,0 liegen.")

        self._note = note
        self._datum = datum

    @property
    def note(self) -> float:
        return self._note

    @property
    def datum(self) -> date:
        return self._datum

    def bestanden(self) -> bool:
        return self._note <= 4.0


class Modul:
    def __init__(
        self,
        modulcode: str,
        bezeichnung: str,
        erreichbare_ects: int,
        pruefungsart: Pruefungsart
    ) -> None:
        if erreichbare_ects <= 0:
            raise ValueError(
                "Die erreichbaren ECTS müssen größer als 0 sein."
            )

        self._modulcode = modulcode
        self._bezeichnung = bezeichnung
        self._erreichbare_ects = erreichbare_ects
        self._status = Modulstatus.NICHT_BEGONNEN
        self._pruefungsart = pruefungsart
        self._pruefungsleistung: Pruefungsleistung | None = None
        self._semester: Semester | None = None

    @property
    def modulcode(self) -> str:
        return self._modulcode

    @property
    def bezeichnung(self) -> str:
        return self._bezeichnung

    @property
    def erreichbare_ects(self) -> int:
        return self._erreichbare_ects

    @property
    def status(self) -> Modulstatus:
        if self._pruefungsleistung is None:
            return self._status

        if self._pruefungsleistung.bestanden():
            return Modulstatus.BESTANDEN

        return Modulstatus.NICHT_BESTANDEN

    @property
    def pruefungsart(self) -> Pruefungsart:
        return self._pruefungsart

    @property
    def pruefungsleistung(
        self
    ) -> Pruefungsleistung | None:
        return self._pruefungsleistung

    @property
    def semester(self) -> Semester | None:
        return self._semester


    def _semester_zuordnen(self, semester: Semester) -> None:
        if self._semester is not None:
            raise ValueError(
                "Das Modul ist bereits einem Semester zugeordnet."
            )

        self._semester = semester
    

    def in_bearbeitung_setzen(self) -> None:
        if self._pruefungsleistung is not None:
            raise ValueError(
                "Für das Modul wurde bereits ein Prüfungsergebnis erfasst."
            )

        self._status = Modulstatus.IN_BEARBEITUNG

    def pruefungsergebnis_erfassen(self, note: float, datum: date) -> None:
        if self._pruefungsleistung is not None:
            raise ValueError(
                "Für das Modul wurde bereits ein Prüfungsergebnis erfasst."
            )

        self._pruefungsleistung = Pruefungsleistung(note, datum)

    def pruefungsergebnis_aendern(self, note: float, datum: date) -> None:
        if self._pruefungsleistung is None:
            raise ValueError(
                "Für das Modul wurde noch kein Prüfungsergebnis erfasst."
            )

        self._pruefungsleistung = Pruefungsleistung(note, datum)


class Semester:
    def __init__(self, nummer: int) -> None:
        if nummer <= 0:
            raise ValueError(
                "Die Semesternummer muss größer als 0 sein."
            )

        self._nummer = nummer
        self._module: list[Modul] = []

    @property
    def nummer(self) -> int:
        return self._nummer

    @property
    def module(self) -> list[Modul]:
        return self._module.copy()

    def modul_hinzufuegen(self, modul: Modul) -> None:
        if modul in self._module:
            raise ValueError(
                "Das Modul ist diesem Semester bereits zugeordnet."
            )

        modul._semester_zuordnen(self)
        self._module.append(modul)

    def berechne_semester_ects(self) -> int:
        return sum(
            modul.erreichbare_ects
            for modul in self._module
            if modul.status == Modulstatus.BESTANDEN
        )



class Studiengang:
    def __init__(
        self,
        bezeichnung: str,
        gesamt_ects: int,
        regelstudienzeit_in_monaten: int,
        zielnote: float = 2.5
    ) -> None:
        if gesamt_ects <= 0:
            raise ValueError(
                "Die Gesamtzahl der ECTS muss größer als 0 sein."
            )

        if regelstudienzeit_in_monaten <= 0:
            raise ValueError(
                "Die Regelstudienzeit muss größer als 0 sein."
            )

        if not 1.0 <= zielnote <= 5.0:
            raise ValueError(
                "Die Zielnote muss zwischen 1,0 und 5,0 liegen."
            )

        self._bezeichnung = bezeichnung
        self._gesamt_ects = gesamt_ects
        self._regelstudienzeit_in_monaten = (
            regelstudienzeit_in_monaten
        )
        self._zielnote = zielnote
        self._semester: list[Semester] = []

    @property
    def bezeichnung(self) -> str:
        return self._bezeichnung

    @property
    def gesamt_ects(self) -> int:
        return self._gesamt_ects

    @property
    def regelstudienzeit_in_monaten(self) -> int:
        return self._regelstudienzeit_in_monaten

    @property
    def zielnote(self) -> float:
        return self._zielnote

    @property
    def semester(self) -> list[Semester]:
        return self._semester.copy()

    def semester_hinzufuegen(
        self,
        semester: Semester
    ) -> None:
        if semester in self._semester:
            raise ValueError(
                "Das Semester wurde bereits hinzugefügt."
            )

        if any(
            vorhandenes_semester.nummer == semester.nummer
            for vorhandenes_semester in self._semester
        ):
            raise ValueError(
                "Ein Semester mit dieser Nummer existiert bereits."
            )

        self._semester.append(semester)

    def berechne_erreichte_ects(self) -> int:
        return sum(
            semester.berechne_semester_ects()
            for semester in self._semester
        )

    def _benotete_pruefungsleistungen(
        self
    ) -> list[Pruefungsleistung]:
        pruefungsleistungen: list[Pruefungsleistung] = []

        for semester in self._semester:
            for modul in semester.module:
                if modul.pruefungsleistung is not None:
                    pruefungsleistungen.append(
                        modul.pruefungsleistung
                    )

        return pruefungsleistungen

    def berechne_notendurchschnitt(
        self
    ) -> float | None:
        pruefungsleistungen = (
            self._benotete_pruefungsleistungen()
        )

        if not pruefungsleistungen:
            return None

        notensumme = sum(
            pruefungsleistung.note
            for pruefungsleistung in pruefungsleistungen
        )

        return notensumme / len(pruefungsleistungen)

    def ermittle_beste_note(self) -> float | None:
        pruefungsleistungen = (
            self._benotete_pruefungsleistungen()
        )

        if not pruefungsleistungen:
            return None

        return min(
            pruefungsleistung.note
            for pruefungsleistung in pruefungsleistungen
        )

    def ermittle_letzte_note(self) -> float | None:
        pruefungsleistungen = (
            self._benotete_pruefungsleistungen()
        )

        if not pruefungsleistungen:
            return None

        letzte_pruefung = max(
            pruefungsleistungen,
            key=lambda pruefungsleistung: pruefungsleistung.datum
        )

        return letzte_pruefung.note

    def notenziel_erreicht(self) -> bool:
        notendurchschnitt = (
            self.berechne_notendurchschnitt()
        )

        if notendurchschnitt is None:
            return False

        return notendurchschnitt <= self._zielnote


class Studierender:
    def __init__(
        self,
        name: str,
        matrikelnummer: int,
        studienbeginn: date,
        studiengang: Studiengang
    ) -> None:
        if not name.strip():
            raise ValueError(
                "Der Name darf nicht leer sein."
            )

        if matrikelnummer <= 0:
            raise ValueError(
                "Die Matrikelnummer muss größer als 0 sein."
            )

        self._name = name
        self._matrikelnummer = matrikelnummer
        self._studienbeginn = studienbeginn
        self._studiengang = studiengang

    @property
    def name(self) -> str:
        return self._name

    @property
    def matrikelnummer(self) -> int:
        return self._matrikelnummer

    @property
    def studienbeginn(self) -> date:
        return self._studienbeginn

    @property
    def studiengang(self) -> Studiengang:
        return self._studiengang

    def studienmonat_berechnen(
        self,
        aktuelles_datum: date | None = None
    ) -> int:
        if aktuelles_datum is None:
            aktuelles_datum = date.today()

        if aktuelles_datum < self._studienbeginn:
            raise ValueError(
                "Das aktuelle Datum liegt vor dem Studienbeginn."
            )

        monate = (
            (aktuelles_datum.year - self._studienbeginn.year) * 12
            + aktuelles_datum.month
            - self._studienbeginn.month
        )

        if aktuelles_datum.day < self._studienbeginn.day:
            monate -= 1

        return monate + 1

    def im_zeitplan(
        self,
        aktuelles_datum: date | None = None
    ) -> bool:
        studienmonat = self.studienmonat_berechnen(
            aktuelles_datum
        )

        erwartete_ects = (
            self._studiengang.gesamt_ects
            * studienmonat
            / self._studiengang.regelstudienzeit_in_monaten
        )

        erreichte_ects = (
            self._studiengang.berechne_erreichte_ects()
        )

        return erreichte_ects >= erwartete_ects