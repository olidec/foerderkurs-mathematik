"""Findet Formeln aus der Standortbestimmung, die in Modulen oder Übungen wieder vorkommen.

Die Standortbestimmung soll Aufgaben enthalten, die die Schülerinnen und Schüler
nicht schon aus dem Kurs kennen. Die Prüfung vergleicht alle mathematischen
Ausdrücke (in $…$ oder \\[…\\]) mit mindestens zwei Ziffern und einem Rechenzeichen.
Einzelne Brüche wie 3/4 werden ignoriert. Ein Treffer ist ein Hinweis, kein Fehler.

  python3 build/ueberschneidung.py
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EINZELBRUCH = re.compile(r"\(\d+\)/\(\d+\)")


def _norm(s: str) -> str:
    s = re.sub(r"\\[dt]?frac\{([^}]*)\}\{([^}]*)\}", r"(\1)/(\2)", s)
    s = s.replace("\\geteilt", ":").replace("\\cdot", "*").replace("\\,", "").replace("\\ ", "")
    s = re.sub(r"\\(left|right|big|Big)", "", s)
    return re.sub(r"\s+", "", s)


def _ohne_loesungen(text: str) -> str:
    """Lösungen und Kurzlösungen entfernen: Dort stehen Ergebnisse, keine Aufgaben."""
    text = re.sub(r"\\begin\{solution\}.*?\\end\{solution\}", "", text, flags=re.S)
    return re.sub(r"^\s*\\kurz\{.*$", "", text, flags=re.M)


def formeln(text: str) -> set[str]:
    """Alle Formelteile mit mindestens zwei Ziffern und einem Rechenzeichen."""
    text = _ohne_loesungen(text)
    gefunden = set()
    for m in re.finditer(r"\$([^$]+)\$|\\\[(.+?)\\\]", text, re.S):
        inhalt = m.group(1) or m.group(2)
        for teil in re.split(r"\\qquad|\\quad|\\text\{[^}]*\}|;|,\\|\\\\", inhalt):
            n = _norm(teil)
            if (len(re.findall(r"\d", n)) >= 2 and re.search(r"[+\-*:/=^<>]", n)
                    and len(n) >= 5 and not EINZELBRUCH.fullmatch(n)):
                gefunden.add(n)
    return gefunden


def standort_formeln() -> set[str]:
    text = _ohne_loesungen(
        (ROOT / "standortbestimmung" / "standortbestimmung.tex").read_text(encoding="utf-8"))
    alle = formeln(text)
    # Inhalte von \nachVersion{…}{…}{…}{…} einzeln, damit jede Version erfasst wird
    for arg in re.findall(r"\{([^{}]*\$[^{}]*)\}", text):
        alle |= formeln(arg)
    return alle


def pruefe(aufgaben=None) -> list[str]:
    """Gibt Hinweise der Form 'Datei/ID: Formel' zurück."""
    sb = standort_formeln()
    hinweise = []
    for datei in sorted((ROOT / "module").glob("**/*.tex")):
        for f in sorted(formeln(datei.read_text(encoding="utf-8")) & sb):
            hinweise.append(f"{datei.relative_to(ROOT)}: {f}")
    for a in aufgaben or []:
        for f in sorted(formeln(a["aufgabe"]) & sb):
            hinweise.append(f"Aufgabe {a['id']}: {f}")
    return hinweise


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(Path(__file__).parent))
    import daten
    treffer = pruefe(daten.lade().aufgaben)
    for t in treffer:
        print(f"Wie in der Standortbestimmung: {t}")
    print(f"{len(treffer)} Überschneidungen gefunden.")
