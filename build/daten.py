"""Daten laden und prüfen: Konfiguration, Modulkatalog, Kursplan, Übungen, LaTeX-Quellen."""

import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parent.parent

TYPEN = ["Routine", "Verständnis", "Fehlersuche", "Umkehrung", "Text", "Check"]
AUFGABEN_ID = re.compile(r"^([1-9])([A-D])-(\d{2})$")
NIVEAUS = "ABCD"


def lies_yaml(pfad):
    with open(pfad, encoding="utf-8") as f:
        return yaml.safe_load(f)


@dataclass
class Modul:
    id: str
    titel: str
    niveau: str = ""
    basis: bool = False
    datei: Path = None          # LaTeX-Quelle, falls vorhanden
    kurz: str = ""              # Kurzbeschreibung aus dem Dateikopf

    @property
    def ist_werkzeug(self):
        return "." not in self.id

    @property
    def strang(self):
        return None if self.ist_werkzeug else int(self.id.split(".")[0])

    @property
    def gruppe(self):
        return self.id[0] if self.ist_werkzeug else None

    @property
    def dateiname(self):
        """Basisname der erzeugten Dateien, z. B. Modul_2-1 oder Werkzeug_D2."""
        return f"Werkzeug_{self.id}" if self.ist_werkzeug else f"Modul_{self.id.replace('.', '-')}"


@dataclass
class Daten:
    config: dict
    straenge: dict
    niveaus: dict
    gruppen: dict
    module: dict                # id -> Modul, in Katalogreihenfolge
    kursplan: dict              # Woche -> Eintrag
    aufgaben: list
    dokumente: dict = field(default_factory=dict)   # weitere Dokumente (Kurs, Standortbestimmung)
    fehler: list = field(default_factory=list)
    warnungen: list = field(default_factory=list)


def kopfdaten(pfad):
    """Liest die Kommentarzeilen «% @schluessel: wert» am Anfang einer LaTeX-Datei."""
    werte = {}
    with open(pfad, encoding="utf-8") as f:
        for zeile in f:
            m = re.match(r"^%\s*@(\w+):\s*(.*?)\s*$", zeile)
            if m:
                werte[m.group(1)] = m.group(2)
            elif zeile.strip() and not zeile.startswith("%"):
                break
    return werte


def feld(aufgabe):
    return aufgabe["id"][:2]


def sortschluessel(aufgabe):
    m = AUFGABEN_ID.match(aufgabe["id"])
    return (int(m.group(1)), NIVEAUS.index(m.group(2)), aufgabe.get("stufe", 9), int(m.group(3)))


def lade():
    config = lies_yaml(REPO / "kurs" / "config.yaml")
    katalog = lies_yaml(REPO / "kurs" / "module.yaml")
    plan = lies_yaml(REPO / "kurs" / "kursplan.yaml")
    d = Daten(config=config, straenge={int(k): v for k, v in katalog["straenge"].items()},
              niveaus=katalog["niveaus"], gruppen=katalog["werkzeuggruppen"],
              module={}, kursplan={int(k): v for k, v in plan["wochen"].items()}, aufgaben=[])

    # --- Modulkatalog --------------------------------------------------------
    for eintrag in katalog["module"]:
        mid = str(eintrag["id"])
        if mid in d.module:
            d.fehler.append(f"module.yaml: Modul {mid} doppelt")
        d.module[mid] = Modul(id=mid, titel=eintrag["titel"], niveau=str(eintrag.get("niveau", "")),
                              basis=bool(eintrag.get("basis", False)))
        m = d.module[mid]
        if m.ist_werkzeug and m.gruppe not in d.gruppen:
            d.fehler.append(f"module.yaml: Modul {mid} gehört zu keiner Werkzeuggruppe")
        if not m.ist_werkzeug and m.strang not in d.straenge:
            d.fehler.append(f"module.yaml: Modul {mid} gehört zu keinem Strang")

    # --- LaTeX-Quellen der Module --------------------------------------------
    for pfad in sorted((REPO / "module").rglob("*.tex")):
        kopf = kopfdaten(pfad)
        mid = kopf.get("id")
        rel = pfad.relative_to(REPO)
        if not mid:
            d.fehler.append(f"{rel}: Kopfzeile «% @id: …» fehlt")
            continue
        if mid not in d.module:
            d.fehler.append(f"{rel}: Modul {mid} steht nicht in kurs/module.yaml")
            continue
        if d.module[mid].datei:
            d.fehler.append(f"{rel}: Modul {mid} hat bereits die Datei {d.module[mid].datei.relative_to(REPO)}")
            continue
        d.module[mid].datei = pfad
        d.module[mid].kurz = kopf.get("kurz", "")

    # --- weitere Dokumente ----------------------------------------------------
    erwartet = {
        "konzept": ("kurs/konzept.tex", "Kurskonzept"),
        "uebersicht": ("kurs/uebersicht.tex", "Übersicht Stränge und Niveaus"),
        "fortschritt": ("kurs/fortschritt.tex", "Vorlage Fortschritt"),
        "standortbestimmung": ("standortbestimmung/standortbestimmung.tex", "Standortbestimmung"),
    }
    for schluessel, (rel, titel) in erwartet.items():
        pfad = REPO / rel
        d.dokumente[schluessel] = {"titel": titel, "datei": pfad if pfad.exists() else None}

    # --- Kursplan -------------------------------------------------------------
    for woche, eintrag in sorted(d.kursplan.items()):
        ids = list(eintrag.get("module", []))
        if eintrag.get("alternative"):
            ids.append(str(eintrag["alternative"]))
        for mid in ids:
            if str(mid) not in d.module:
                d.fehler.append(f"kursplan.yaml: Woche {woche}: unbekanntes Modul {mid}")
        eintrag["module"] = [str(x) for x in eintrag.get("module", [])]
        if eintrag.get("alternative"):
            eintrag["alternative"] = str(eintrag["alternative"])

    # --- Übungsdatenbank ------------------------------------------------------
    ids = set()
    for pfad in sorted((REPO / "uebungen" / "db").glob("*.yaml")):
        daten = lies_yaml(pfad)
        strang = daten.get("strang")
        for a in daten.get("aufgaben", []) or []:
            ort = f"{pfad.name}: {a.get('id', '(ohne id)')}"
            a["_datei"] = pfad.name
            if not AUFGABEN_ID.match(str(a.get("id", ""))):
                d.fehler.append(f"{ort}: ungültige id (erwartet z. B. 3B-07)")
                continue
            if a["id"] in ids:
                d.fehler.append(f"{ort}: id doppelt vergeben")
            ids.add(a["id"])
            if int(a["id"][0]) != strang:
                d.fehler.append(f"{ort}: id passt nicht zu Strang {strang} der Datei")
            for s in ("modul", "stufe", "typ", "aufgabe", "loesung"):
                if s not in a:
                    d.fehler.append(f"{ort}: Feld «{s}» fehlt")
            a["modul"] = str(a.get("modul", ""))
            if a["modul"] and a["modul"] not in d.module:
                d.fehler.append(f"{ort}: unbekanntes Modul {a['modul']}")
            elif a["modul"] and d.module[a["modul"]].strang != strang:
                d.fehler.append(f"{ort}: Modul {a['modul']} gehört nicht zu Strang {strang}")
            if a.get("stufe") not in (1, 2, 3):
                d.fehler.append(f"{ort}: stufe muss 1, 2 oder 3 sein")
            if a.get("typ") not in TYPEN:
                d.fehler.append(f"{ort}: unbekannter typ «{a.get('typ')}»")
            for fe in a.get("fehler") or []:
                if "antwort" not in fe or "hinweis" not in fe:
                    d.fehler.append(f"{ort}: Eintrag unter «fehler» braucht antwort und hinweis")
            d.aufgaben.append(a)
    for a in d.aufgaben:
        if a.get("bruecke") and a["bruecke"] not in ids:
            d.fehler.append(f"{a['_datei']}: {a['id']}: Brücke zu unbekannter Aufgabe {a['bruecke']}")

    # --- Hinweise -------------------------------------------------------------
    fehlend = [m.id for m in d.module.values() if not m.datei]
    if fehlend:
        d.warnungen.append(f"{len(fehlend)} Module noch ohne Datei: {', '.join(fehlend)}")
    return d


def module_bis_woche(d, woche):
    """Strangmodule des Beispielkurses bis und mit dieser Woche, in Kursreihenfolge."""
    ergebnis = []
    for w in sorted(d.kursplan):
        if w > woche:
            break
        for mid in d.kursplan[w].get("module", []):
            if not d.module[mid].ist_werkzeug and mid not in ergebnis:
                ergebnis.append(mid)
    return ergebnis
