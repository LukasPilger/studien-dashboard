import tkinter as tk
from datetime import date
from tkinter import messagebox, simpledialog, ttk
from src.modelle import Pruefungsart
from src.controller import DashboardController


class DashboardGUI:
    def __init__(self, controller: DashboardController) -> None:
        self._controller = controller
        self._fenster = tk.Tk()
        self._fenster.title("Studien-Dashboard")
        self._fenster.geometry("850x420")

        inhalt = ttk.Frame(self._fenster, padding=16)
        inhalt.pack(fill="both", expand=True)

        kopf = ttk.LabelFrame(inhalt, text="Studieninformationen", padding=10)
        kopf.pack(fill="x", pady=(0, 12))
        kopf.columnconfigure(0, weight=1)

        self._person_text = ttk.Label(kopf, justify="left")
        self._person_text.grid(row=0, column=0, sticky="w")

        self._studiengang_text = ttk.Label(kopf)
        self._studiengang_text.grid(row=0, column=1, sticky="ne", padx=(12, 0))

        ziele = ttk.Frame(inhalt)
        ziele.pack(fill="x", pady=(0, 12))
        ziele.columnconfigure(0, weight=1, uniform="ziele")
        ziele.columnconfigure(1, weight=1, uniform="ziele")

        fortschritt_box = ttk.LabelFrame(
            ziele, text="Ziel 1: Abschluss in 3 Jahren", padding=10
        )
        fortschritt_box.grid(row=0, column=0, sticky="nsew", padx=(0, 6))

        noten_box = ttk.LabelFrame(
            ziele, text="Ziel 2: Notendurchschnitt 2,5 oder besser", padding=10
        )
        noten_box.grid(row=0, column=1, sticky="nsew", padx=(6, 0))

        self._fortschritt_text = ttk.Label(fortschritt_box, justify="left")
        self._fortschritt_text.pack(anchor="w")

        self._fortschritt = ttk.Progressbar(fortschritt_box, mode="determinate")
        self._fortschritt.pack(fill="x", pady=(8, 0))

        ttk.Label(fortschritt_box, text="Studienzeit").pack(
            anchor="w", pady=(8, 0)
        )
        self._zeitfortschritt = ttk.Progressbar(
            fortschritt_box, mode="determinate"
        )
        self._zeitfortschritt.pack(fill="x", pady=(4, 0))

        self._noten_text = ttk.Label(noten_box, justify="left")
        self._noten_text.pack(anchor="w")

        spalten = {
            "code": ("Modulcode", 90),
            "modul": ("Modul", 240),
            "ects": ("Erreichbare ECTS", 110),
            "status": ("Status", 110),
            "pruefungsart": ("Prüfungsart", 130),
            "note": ("Note", 65),
        }

        self._modulliste = ttk.Treeview(
            inhalt, columns=list(spalten), show="headings"
        )
        for spalte, (titel, breite) in spalten.items():
            self._modulliste.heading(spalte, text=titel)
            self._modulliste.column(spalte, width=breite)

        aktionsleiste = ttk.Frame(inhalt)
        aktionsleiste.pack(side="bottom", fill="x", pady=(8, 0))

        ttk.Button(
            aktionsleiste,
            text="Modul hinzufügen",
            command=self.modul_erfassen,
        ).pack(side="left", padx=(0, 8))

        ttk.Button(
            aktionsleiste,
            text="Prüfungsergebnis erfassen oder ändern",
            command=self.pruefungsergebnis_erfassen,
        ).pack(side="left", padx=(0, 8))

        ttk.Button(
            aktionsleiste,
            text="Daten speichern",
            command=self.daten_speichern,
        ).pack(side="left")

        self._modulliste.pack(fill="both", expand=True)

        

    @staticmethod
    def _note_anzeigen(note: float | None) -> str:
        if note is None:
            return "Noch keine Note"
        return f"{note:.2f}".rstrip("0").rstrip(".").replace(".", ",")

    def dashboard_aktualisieren(self) -> None:
        daten = self._controller.dashboard_daten_ermitteln()
        self._person_text.config(
            text=f"Studierender: {daten.name}\nMatrikelnummer: {daten.matrikelnummer}"
        )
        self._studiengang_text.config(
            text=f"Studiengang: {daten.studiengang_bezeichnung}"
        )
        zeitplan = "Im Zeitplan" if daten.im_zeitplan else "Nicht im Zeitplan"

        self._fortschritt_text.config(
            text=(
                f"Erreichte ECTS: {daten.erreichte_ects} von {daten.gesamt_ects}\n"
                f"Studienmonat: {daten.studienmonat} "
                f"von {daten.regelstudienzeit_in_monaten}\n"
                f"Status: {zeitplan}"
            )
        )
        self._noten_text.config(
            text=(
                f"Notendurchschnitt: {self._note_anzeigen(daten.notendurchschnitt)}\n"
                f"Beste Note: {self._note_anzeigen(daten.beste_note)}\n"
                f"Letzte Note: {self._note_anzeigen(daten.letzte_note)}"
            )
        )
        self._fortschritt.config(
            maximum=daten.gesamt_ects, value=daten.erreichte_ects
        )

        self._zeitfortschritt.config(
            maximum=daten.regelstudienzeit_in_monaten,
            value=min(daten.studienmonat, daten.regelstudienzeit_in_monaten),
        )

        for zeile in self._modulliste.get_children():
            self._modulliste.delete(zeile)

        for kurs in daten.kurse:
            self._modulliste.insert(
                "", "end",
                values=(
                    kurs.modulcode,
                    kurs.bezeichnung,
                    kurs.erreichbare_ects,
                    kurs.status.value,
                    kurs.pruefungsart.value,
                    "-" if kurs.note is None else self._note_anzeigen(kurs.note),
                ),
            )

    def pruefungsergebnis_erfassen(self) -> None:
        auswahl = self._modulliste.selection()
        if len(auswahl) != 1:
            messagebox.showwarning(
                "Modul auswählen",
                "Bitte wähle genau ein Modul in der Tabelle aus.",
                parent=self._fenster,
            )
            return

        modulcode = self._modulliste.set(auswahl[0], "code")

        try:
            modul = self._controller.modul_ermitteln(modulcode)
            ergebnis = modul.pruefungsleistung

            eingabe = simpledialog.askstring(
                "Prüfungsnote",
                "Note eingeben, zum Beispiel 2,3:",
                initialvalue="" if ergebnis is None else str(ergebnis.note),
                parent=self._fenster,
            )
            if eingabe is None:
                return

            note = float(eingabe.strip().replace(",", "."))

            datum_eingabe = simpledialog.askstring(
                "Prüfungsdatum",
                "Datum im Format JJJJ-MM-TT:",
                initialvalue=(
                    date.today().isoformat()
                    if ergebnis is None
                    else ergebnis.datum.isoformat()
                ),
                parent=self._fenster,
            )
            if datum_eingabe is None:
                return

            try:
                datum = date.fromisoformat(datum_eingabe.strip())
            except ValueError:
                raise ValueError(
                    "Bitte gib das Prüfungsdatum im Format JJJJ-MM-TT ein."
                ) from None

            if ergebnis is None:
                self._controller.pruefungsergebnis_erfassen(modul, note, datum)
            else:
                self._controller.pruefungsergebnis_aendern(modul, note, datum)

        except ValueError as fehler:
            messagebox.showerror("Ungültige Eingabe", str(fehler), parent=self._fenster)
            return

        self.dashboard_aktualisieren()

    def daten_speichern(self) -> None:
        try:
            self._controller.daten_speichern()
        except OSError as fehler:
            messagebox.showerror(
                "Speichern fehlgeschlagen",
                f"Die Daten konnten nicht gespeichert werden:\n{fehler}",
                parent=self._fenster,
            )
            return

        messagebox.showinfo(
            "Gespeichert",
            "Die Studiendaten wurden gespeichert.",
            parent=self._fenster,
        )

    def modul_erfassen(self) -> None:
        semester_nummer = simpledialog.askinteger(
            "Semester", "Nummer des vorhandenen Semesters:",
            minvalue=1, initialvalue=1, parent=self._fenster,
        )
        if semester_nummer is None:
            return

        modulcode = simpledialog.askstring(
            "Modulcode", "Modulcode eingeben:",
            parent=self._fenster,
        )
        if modulcode is None:
            return

        bezeichnung = simpledialog.askstring(
            "Modulbezeichnung", "Bezeichnung eingeben:",
            parent=self._fenster,
        )
        if bezeichnung is None:
            return

        ects = simpledialog.askinteger(
            "ECTS", "Erreichbare ECTS eingeben:",
            minvalue=1, parent=self._fenster,
        )
        if ects is None:
            return

        pruefungsarten = list(Pruefungsart)
        auswahltext = "\n".join(
            f"{nummer}: {art.value}"
            for nummer, art in enumerate(pruefungsarten, start=1)
        )
        auswahl = simpledialog.askinteger(
            "Prüfungsart", f"Nummer der Prüfungsart eingeben:\n{auswahltext}",
            minvalue=1, maxvalue=len(pruefungsarten), parent=self._fenster,
        )
        if auswahl is None:
            return

        try:
            self._controller.modul_anlegen(
                semester_nummer,
                modulcode,
                bezeichnung,
                ects,
                pruefungsarten[auswahl - 1],
            )
        except ValueError as fehler:
            messagebox.showerror(
                "Modul konnte nicht angelegt werden",
                str(fehler),
                parent=self._fenster,
            )
            return

        self.dashboard_aktualisieren()

    def starten(self) -> None:
        self.dashboard_aktualisieren()
        self._fenster.mainloop()