"""Übungsblätter pro Feld und gemischte Übungen als LaTeX erzeugen."""

import random

from daten import feld, module_bis_woche, sortschluessel

KOPF = r"""% Automatisch erzeugt aus uebungen/db/ – Änderungen dort vornehmen.
\documentclass[11pt]{exam}
% \printanswers   % aktivieren: Lösungen für Lehrpersonen
\usepackage{foerderkurs}
\begin{document}
"""

SICHERHEIT = (r"\ifprintanswers\else\begin{tcolorbox}[fkbasis, colframe=fkgrau, colback=white]"
              r"\small Notieren Sie bei jeder Aufgabe, bevor Sie kontrollieren, wie sicher Sie "
              r"sind: 1 = rate nur, 4 = ganz sicher.\end{tcolorbox}\fi")


def tex_aufgabe(a, kopf_fuer_alle):
    raum = a.get("raum", 2.5)
    kopf = rf"\aufgabenkopf{{{a['id']}}}{{{a['stufe']}}}{{{a['typ']}}}{{{a.get('modul', '')}}}"
    if not kopf_fuer_alle:
        kopf = rf"\ifprintanswers{kopf}\fi"
    teile = [rf"\needspace{{\dimexpr {raum}cm + 6\baselineskip\relax}}",
             r"\question", kopf, a["aufgabe"].strip(),
             r"\begin{solution}", a["loesung"].strip()]
    if a.get("weg"):
        teile.append(r"\par\smallskip\textit{Lösungsweg:} " + a["weg"].strip())
    if a.get("fehler"):
        teile += [r"\par\smallskip\textit{Typische Fehler:}", r"\begin{itemize}"]
        teile += [rf"  \item {f['antwort']}: {f['hinweis']}" for f in a["fehler"]]
        teile.append(r"\end{itemize}")
    teile.append(r"\end{solution}")
    kurz = a["loesung"].strip()
    for f in a.get("fehler") or []:
        kurz += rf"\par{{\small\emph{{Haben Sie {f['antwort']}?}} {f['hinweis']}}}"
    teile += [rf"\kurz{{{kurz}}}", rf"\raum{{{raum}cm}}", ""]
    return "\n".join(teile)


def blatt_tex(aufgaben, titel, untertitel, kopf_fuer_alle=True):
    z = [KOPF, rf"\uebungsblatt{{{titel}}}{{{untertitel}}}", SICHERHEIT, r"\begin{questions}"]
    z += [tex_aufgabe(a, kopf_fuer_alle) for a in aufgaben]
    z += [r"\end{questions}", r"\kurzloesungen", r"\end{document}"]
    return "\n".join(z) + "\n"


# ---------------------------------------------------------------------------
# Übungsblätter pro Feld
# ---------------------------------------------------------------------------
def feldblaetter(d):
    """Liefert Liste von (feld, titel, aufgaben) für alle Felder mit Aufgaben (Niveaus A–C)."""
    erlaubt = set(d.config["mischserien"]["niveaus"])
    felder = {}
    for a in d.aufgaben:
        if a["id"][1] in erlaubt:
            felder.setdefault(feld(a), []).append(a)
    ergebnis = []
    for f in sorted(felder, key=lambda f: (int(f[0]), "ABCD".index(f[1]))):
        liste = sorted(felder[f], key=lambda a: (a["typ"] == "Check",) + sortschluessel(a))
        titel = f"{d.straenge[int(f[0])]}: {d.niveaus[f[1]]}"
        ergebnis.append((f, titel, liste))
    return ergebnis


# ---------------------------------------------------------------------------
# Gemischte Übungen
# ---------------------------------------------------------------------------
def mischserien(d):
    """Liefert Liste von (woche, version, aufgaben) gemäss Kursplan und config.yaml."""
    cfg = d.config["mischserien"]
    anzahl, versionen = cfg["aufgaben"], cfg["versionen"]
    n_neu = round(anzahl * cfg["anteil_neu"])
    erlaubt = set(cfg["niveaus"])
    letzte_modulwoche = max(w for w, e in d.kursplan.items() if e.get("module"))

    ergebnis = []
    for woche in range(cfg["ab_woche"], letzte_modulwoche + 1):
        eintrag = d.kursplan.get(woche, {})
        if eintrag.get("test") or not eintrag.get("module"):
            continue  # Wochen mit Standortbestimmung oder ohne Modul
        behandelt = module_bis_woche(d, woche)
        zuletzt = set(behandelt[-cfg["zuletzt"]:])
        pool = [a for a in d.aufgaben if a["modul"] in behandelt
                and a["id"][1] in erlaubt and a["typ"] != "Check"]
        if len(pool) < 3:
            d.warnungen.append(f"Mischserie Woche {woche}: nur {len(pool)} Aufgaben verfügbar, übersprungen")
            continue
        bereits = set()
        for v in versionen:
            rng = random.Random(f"mix-{woche}-{v}")
            neu = [a for a in pool if a["modul"] in zuletzt]
            alt = [a for a in pool if a["modul"] not in zuletzt]
            # Aufgaben der anderen Version dieser Woche möglichst vermeiden
            neu.sort(key=lambda a: (a["id"] in bereits, rng.random()))
            alt.sort(key=lambda a: (a["id"] in bereits, rng.random()))
            wahl = neu[:n_neu] + alt[:anzahl - n_neu]
            rest = [a for a in neu[n_neu:] + alt[anzahl - n_neu:] if a not in wahl]
            rest.sort(key=lambda a: (a["id"] in bereits, rng.random()))
            wahl += rest[:anzahl - len(wahl)]
            rng.shuffle(wahl)
            bereits |= {a["id"] for a in wahl}
            ergebnis.append((woche, v, wahl))
        if len(pool) < anzahl:
            d.warnungen.append(f"Mischserie Woche {woche}: nur {len(pool)} Aufgaben im Pool")
    return ergebnis


def misch_tex(woche, version, aufgaben):
    return blatt_tex(aufgaben, f"Gemischte Übungen {woche}{version}",
                     f"Themen bis Woche {woche}", kopf_fuer_alle=False)
