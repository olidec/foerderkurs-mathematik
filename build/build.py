#!/usr/bin/env python3
"""
build.py – baut alle Materialien und die Website nach _site/

  python3 build/build.py               alles bauen
  python3 build/build.py --pruefen     nur Daten prüfen (schnell)
  python3 build/build.py --ohne-pdf    Website ohne LaTeX (zum Testen des Layouts)
  python3 build/build.py -j 8          mit 8 parallelen LaTeX-Läufen

Voraussetzungen: Python 3 mit PyYAML und Jinja2, eine LaTeX-Installation mit pdflatex.
Die Lehrpersonenseiten werden hier nicht verschlüsselt; das macht die GitHub Action.
"""

import argparse
import os
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from jinja2 import Environment, FileSystemLoader, select_autoescape  # noqa: E402

import blaetter  # noqa: E402
import daten  # noqa: E402
import latex  # noqa: E402
import ueberschneidung  # noqa: E402

REPO = daten.REPO
HIER = Path(__file__).resolve().parent
SITE = REPO / "_site"


# ---------------------------------------------------------------------------
# Aufträge sammeln: jedes Dokument mit Name, LaTeX-Text und Art
# ---------------------------------------------------------------------------
def auftraege(d):
    """Liefert dict name -> {tex, art, titel, ...}."""
    jobs = {}
    for m in d.module.values():
        if m.datei:
            jobs[m.dateiname] = {"tex": m.datei.read_text(encoding="utf-8"), "art": "modul", "modul": m}

    for schluessel, dok in d.dokumente.items():
        if not dok["datei"]:
            continue
        tex = dok["datei"].read_text(encoding="utf-8")
        if schluessel == "standortbestimmung":
            for n in (1, 2, 3, 4):
                jobs[f"Standortbestimmung_{n}"] = {"tex": latex.mit_version(tex, n), "art": "test",
                                                   "version": n, "quelle": tex}
        else:
            jobs[dok["datei"].stem.capitalize()] = {"tex": tex, "art": "kurs", "schluessel": schluessel}

    for f, titel, liste in blaetter.feldblaetter(d):
        jobs[f"Uebung_{f}"] = {"tex": blaetter.blatt_tex(liste, titel, f"Feld {f}"), "art": "feld",
                               "feld": f, "titel": titel, "anzahl": len(liste)}

    for woche, v, liste in blaetter.mischserien(d):
        jobs[f"Mix_{woche:02d}{v}"] = {"tex": blaetter.misch_tex(woche, v, liste), "art": "mix",
                                       "woche": woche, "version": v, "ids": [a["id"] for a in liste]}
    return jobs


def kompiliere_alle(jobs, titel, parallel):
    pdf, lp, tex = SITE / "pdf", SITE / "pdf" / "lp", SITE / "tex"
    for o in (pdf, lp, tex):
        o.mkdir(parents=True, exist_ok=True)

    def eins(name):
        job = jobs[name]
        fehler = latex.kompiliere(job["tex"], pdf / f"{name}.pdf", titel)
        fehler = fehler or latex.kompiliere(latex.mit_loesungen(job["tex"]), lp / f"{name}_LP.pdf", titel)
        return name, fehler

    meldungen = []
    with ThreadPoolExecutor(max_workers=parallel) as ex:
        for i, (name, fehler) in enumerate(ex.map(eins, sorted(jobs)), 1):
            status = "FEHLER" if fehler else "ok"
            print(f"  [{i:3d}/{len(jobs)}] {name:28s} {status}", flush=True)
            if fehler:
                meldungen.append(f"{name}:\n{fehler}")

    # eigenständige .tex-Dateien (bei der Standortbestimmung eine Quelle für alle Versionen)
    for name, job in jobs.items():
        if job["art"] == "test":
            if job["version"] == 1:
                (tex / "Standortbestimmung.tex").write_text(latex.eigenstaendig(job["quelle"], titel), encoding="utf-8")
            continue
        (tex / f"{name}.tex").write_text(latex.eigenstaendig(job["tex"], titel), encoding="utf-8")
    shutil.copy(latex.STY, tex / "foerderkurs.sty")
    return meldungen


# ---------------------------------------------------------------------------
# Website
# ---------------------------------------------------------------------------
def seiten(d, jobs):
    vorhanden = set(jobs)

    def link(name):
        return f"pdf/{name}.pdf" if name in vorhanden else None

    def moduleintrag(m):
        return {"id": m.id, "titel": m.titel, "niveau": m.niveau, "kurz": m.kurz, "basis": m.basis,
                "pdf": link(m.dateiname), "lp": f"pdf/lp/{m.dateiname}_LP.pdf" if m.dateiname in vorhanden else None,
                "tex": f"tex/{m.dateiname}.tex" if m.dateiname in vorhanden else None}

    straenge = []
    for nr, titel in d.straenge.items():
        module = [moduleintrag(m) for m in d.module.values() if m.strang == nr]
        felder = {n: link(f"Uebung_{nr}{n}") for n in d.config["mischserien"]["niveaus"]}
        straenge.append({"nr": nr, "titel": titel, "module": module, "felder": felder})

    werkzeug = [{"kuerzel": k, "titel": t,
                 "module": [moduleintrag(m) for m in d.module.values() if m.gruppe == k]}
                for k, t in d.gruppen.items()]

    wochen = {}
    for name, job in jobs.items():
        if job["art"] == "mix":
            wochen.setdefault(job["woche"], {})[job["version"]] = name
    mix = [{"woche": w, "versionen": wochen[w]} for w in sorted(wochen)]

    plan = []
    for w in sorted(d.kursplan):
        e = d.kursplan[w]
        plan.append({"woche": w, "monat": e.get("monat", ""), "test": e.get("test"),
                     "module": [moduleintrag(d.module[i]) for i in e.get("module", [])],
                     "alternative": moduleintrag(d.module[e["alternative"]]) if e.get("alternative") else None,
                     "text": e.get("text", ""), "hinweis": e.get("hinweis", ""),
                     "mix": wochen.get(w, {})})

    dokumente = []
    for schluessel, dok in d.dokumente.items():
        if schluessel == "standortbestimmung":
            continue
        name = dok["datei"].stem.capitalize() if dok["datei"] else None
        dokumente.append({"titel": dok["titel"], "name": name if name in vorhanden else None})
    tests = [n for n in (1, 2, 3, 4) if f"Standortbestimmung_{n}" in vorhanden]

    feldliste = [{"name": n, "feld": j["feld"], "titel": j["titel"], "anzahl": j["anzahl"]}
                 for n, j in sorted(jobs.items()) if j["art"] == "feld"]

    env = Environment(loader=FileSystemLoader(HIER / "vorlagen"), autoescape=select_autoescape(["html"]),
                      trim_blocks=True, lstrip_blocks=True)
    zugang = d.config.get("zugang", {}) or {}
    kontext = {"kurstitel": d.config["kurstitel"], "untertitel": d.config.get("untertitel", ""),
               "repository": d.config.get("repository", "").rstrip("/"),
               "zugang": {"email": zugang.get("email", ""), "web3forms_key": zugang.get("web3forms_key", "")},
               "impressum": {k: str(v or "").strip() for k, v in (d.config.get("impressum") or {}).items()},
               "stand": date.today().strftime("%d.%m.%Y"), "straenge": straenge, "werkzeug": werkzeug,
               "mix": mix, "plan": plan, "dokumente": dokumente, "tests": tests, "felder": feldliste,
               "niveaus": d.niveaus, "module_gesamt": len(d.module),
               "module_fertig": sum(1 for m in d.module.values() if m.datei)}

    (SITE / "lehrpersonen").mkdir(parents=True, exist_ok=True)
    (SITE / "index.html").write_text(env.get_template("schueler.html").render(basis="", **kontext), encoding="utf-8")
    (SITE / "zugang.html").write_text(env.get_template("zugang.html").render(basis="", **kontext), encoding="utf-8")
    (SITE / "impressum.html").write_text(env.get_template("impressum.html").render(basis="", **kontext), encoding="utf-8")
    # Hinweis für die Passwortseite (liest die GitHub Action beim Verschlüsseln)
    website = d.config.get("website", "").rstrip("/")
    hinweis = "Dieser Bereich ist für Lehrpersonen bestimmt."
    if website:
        hinweis += f" Noch kein Passwort? Zugang anfragen unter {website}/zugang.html"
    (REPO / "_passwort_hinweis.txt").write_text(hinweis, encoding="utf-8")
    for seite in ("index", "mitwirken"):
        html = env.get_template(f"{seite}_lp.html").render(basis="../", **kontext)
        (SITE / "lehrpersonen" / f"{seite}.html").write_text(html, encoding="utf-8")
    shutil.copy(HIER / "vorlagen" / "style.css", SITE / "style.css")
    (SITE / ".nojekyll").write_text("")


# ---------------------------------------------------------------------------
def main():
    p = argparse.ArgumentParser(description="Materialien und Website bauen")
    p.add_argument("--pruefen", action="store_true", help="nur Daten prüfen")
    p.add_argument("--ohne-pdf", action="store_true", help="kein LaTeX, nur Website")
    p.add_argument("-j", type=int, default=os.cpu_count() or 2, help="parallele LaTeX-Läufe")
    args = p.parse_args()

    d = daten.lade()
    for w in d.warnungen:
        print(f"Hinweis: {w}")
    if d.fehler:
        print("\n".join(f"FEHLER: {f}" for f in d.fehler))
        sys.exit(f"{len(d.fehler)} Fehler in den Daten. Nichts gebaut.")
    print(f"Daten in Ordnung: {len(d.module)} Module im Katalog, "
          f"{sum(1 for m in d.module.values() if m.datei)} mit Datei, {len(d.aufgaben)} Aufgaben.")
    for h in ueberschneidung.pruefe(d.aufgaben):
        print(f"Hinweis: wie in der Standortbestimmung: {h}")
    if args.pruefen:
        return

    bisher = len(d.warnungen)
    jobs = auftraege(d)
    for w in d.warnungen[bisher:]:
        print(f"Hinweis: {w}")
    if SITE.exists():
        shutil.rmtree(SITE)
    SITE.mkdir()

    meldungen = []
    if not args.ohne_pdf:
        print(f"Kompiliere {len(jobs)} Dokumente in je zwei Versionen …")
        meldungen = kompiliere_alle(jobs, d.config["kurstitel"], args.j)
        if meldungen:
            fehlerhaft = {m.split(":")[0] for m in meldungen}
            jobs = {n: j for n, j in jobs.items() if n not in fehlerhaft}
    seiten(d, jobs)
    print(f"Website in {SITE.relative_to(REPO)}/ erstellt.")
    if meldungen:
        print("\n\n".join(meldungen))
        sys.exit(f"{len(meldungen)} Dokumente liessen sich nicht kompilieren.")


if __name__ == "__main__":
    main()
