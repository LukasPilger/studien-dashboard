from src.dashboard_daten import DashboardDaten, KursDaten
from src.modelle import Modul, Pruefungsart, Semester, Studierender
from src.json_speicher import JsonSpeicher
from datetime import date



class DashboardController:
    def __init__(
        self,
        studierender: Studierender,
        datenspeicher: JsonSpeicher,
    ) -> None:
        self._studierender = studierender
        self._datenspeicher = datenspeicher

    def daten_speichern(self) -> None:
        self._datenspeicher.speichern(self._studierender)

    def daten_laden(self) -> None:
        self._studierender = self._datenspeicher.laden()

    def modul_hinzufuegen(self, semester: Semester, modul: Modul) -> None:
        if semester not in self._studierender.studiengang.semester:
            raise ValueError("Das Semester gehört nicht zum aktuellen Studiengang.")

        semester.modul_hinzufuegen(modul)

    def modul_anlegen(
        self,
        semester_nummer: int,
        modulcode: str,
        bezeichnung: str,
        erreichbare_ects: int,
        pruefungsart: Pruefungsart,
    ) -> None:
        modulcode = modulcode.strip().upper()
        bezeichnung = bezeichnung.strip()

        if not modulcode or not bezeichnung:
            raise ValueError("Modulcode und Bezeichnung dürfen nicht leer sein.")

        semester_liste = self._studierender.studiengang.semester

        zielsemester = next(
            (semester for semester in semester_liste
             if semester.nummer == semester_nummer),
            None,
        )
        if zielsemester is None:
            raise ValueError(f"Semester {semester_nummer} ist nicht vorhanden.")

        if any(
            modul.modulcode.strip().upper() == modulcode
            for semester in semester_liste
            for modul in semester.module
        ):
            raise ValueError(f"Der Modulcode {modulcode} ist bereits vergeben.")

        modul = Modul(modulcode, bezeichnung, erreichbare_ects, pruefungsart)
        self.modul_hinzufuegen(zielsemester, modul)

    def _pruefe_modulzugehoerigkeit(self, modul: Modul) -> None:
        for semester in self._studierender.studiengang.semester:
            if any(eintrag is modul for eintrag in semester.module):
                return

        raise ValueError("Das Modul gehört nicht zum aktuellen Studiengang.")

    def pruefungsergebnis_erfassen(
        self, modul: Modul, note: float, datum: date
    ) -> None:
        self._pruefe_modulzugehoerigkeit(modul)
        modul.pruefungsergebnis_erfassen(note, datum)

    def pruefungsergebnis_aendern(
        self, modul: Modul, note: float, datum: date
    ) -> None:
        self._pruefe_modulzugehoerigkeit(modul)
        modul.pruefungsergebnis_aendern(note, datum)

    def modul_ermitteln(self, modulcode: str) -> Modul:
        treffer = [
            modul
            for semester in self._studierender.studiengang.semester
            for modul in semester.module
            if modul.modulcode == modulcode
        ]

        if len(treffer) != 1:
            raise ValueError(f"Modulcode {modulcode} ist nicht eindeutig zugeordnet.")

        return treffer[0]

    def dashboard_daten_ermitteln(self) -> DashboardDaten:
        studierender = self._studierender
        studiengang = studierender.studiengang
        kurse: list[KursDaten] = []

        for semester in studiengang.semester:
            for modul in semester.module:
                pruefungsleistung = modul.pruefungsleistung
                kurse.append(
                    KursDaten(
                        modulcode=modul.modulcode,
                        bezeichnung=modul.bezeichnung,
                        erreichbare_ects=modul.erreichbare_ects,
                        status=modul.status,
                        pruefungsart=modul.pruefungsart,
                        note=pruefungsleistung.note if pruefungsleistung is not None else None,
                    )
                )

        return DashboardDaten(
            name=studierender.name,
            matrikelnummer=studierender.matrikelnummer,
            studiengang_bezeichnung=studiengang.bezeichnung,    
            erreichte_ects=studiengang.berechne_erreichte_ects(),
            gesamt_ects=studiengang.gesamt_ects,
            studienmonat=studierender.studienmonat_berechnen(),
            regelstudienzeit_in_monaten=studiengang.regelstudienzeit_in_monaten,
            im_zeitplan=studierender.im_zeitplan(),
            notendurchschnitt=studiengang.berechne_notendurchschnitt(),
            beste_note=studiengang.ermittle_beste_note(),
            letzte_note=studiengang.ermittle_letzte_note(),
            kurse=kurse,
        )