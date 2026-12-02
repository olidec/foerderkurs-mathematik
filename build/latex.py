"""LaTeX kompilieren und eigenständige .tex-Dateien erzeugen."""

import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from daten import REPO

STY = REPO / "foerderkurs.sty"
LOESUNGSZEILE = re.compile(r"(?m)^%\s*\\printanswers\b.*$")


def kurstitel_tex(titel):
    ersatz = {"&": r"\&", "%": r"\%", "#": r"\#", "_": r"\_"}
    sicher = "".join(ersatz.get(z, z) for z in titel)
    return f"\\newcommand{{\\kurs}}{{{sicher}}}\n"


def mit_loesungen(tex):
    """Aktiviert die Zeile «% \\printanswers» (oder fügt sie nach \\documentclass ein)."""
    if LOESUNGSZEILE.search(tex):
        return LOESUNGSZEILE.sub(r"\\printanswers", tex, count=1)
    return re.sub(r"(\\documentclass[^\n]*\n)", r"\1\\printanswers\n", tex, count=1)


def mit_version(tex, nummer):
    """Setzt \\version{n}; fehlt die Zeile, wird sie vor \\begin{document} eingefügt."""
    if re.search(r"(?m)^\\version\{\d\}", tex):
        return re.sub(r"(?m)^\\version\{\d\}", f"\\\\version{{{nummer}}}", tex, count=1)
    return tex.replace("\\begin{document}", f"\\version{{{nummer}}}\n\\begin{{document}}", 1)


def eigenstaendig(tex, titel):
    """Ersetzt \\usepackage{foerderkurs} durch den Inhalt der Stildatei.

    Ergebnis: eine .tex-Datei, die ohne weitere Dateien kompiliert (z. B. in Overleaf).
    """
    sty = STY.read_text(encoding="utf-8")
    zeilen = []
    for z in sty.splitlines():
        if z.startswith(("\\NeedsTeXFormat", "\\ProvidesPackage", "\\endinput")):
            continue
        if z.startswith("\\InputIfFileExists{kurstitel.tex}"):
            z = kurstitel_tex(titel).strip()
        zeilen.append(z)
    eingebettet = ("% ===== Layout (foerderkurs.sty, eingebunden) =====\n\\makeatletter\n"
                   + "\n".join(zeilen) + "\n\\makeatother\n% ===== Ende Layout =====")
    return re.sub(r"\\usepackage\{foerderkurs\}", lambda _: eingebettet, tex, count=1)


def kompiliere(tex, ziel_pdf, titel):
    """Kompiliert den LaTeX-Text nach ziel_pdf. Gibt None oder eine Fehlermeldung zurück."""
    ziel_pdf = Path(ziel_pdf)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        shutil.copy(STY, tmp / "foerderkurs.sty")
        (tmp / "kurstitel.tex").write_text(kurstitel_tex(titel), encoding="utf-8")
        (tmp / "dokument.tex").write_text(tex, encoding="utf-8")
        for _ in range(2):  # zweimal für Seitenzahlen
            r = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "dokument.tex"],
                               cwd=tmp, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                               text=True, errors="replace")
            if r.returncode != 0:
                break
        if r.returncode != 0 or not (tmp / "dokument.pdf").exists():
            log = (tmp / "dokument.log").read_text(errors="replace") if (tmp / "dokument.log").exists() else r.stdout
            fehlerzeilen = [z for z in log.splitlines() if z.startswith("!") or z.startswith("l.")]
            return "\n".join(fehlerzeilen[:6]) or log[-800:]
        ziel_pdf.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(tmp / "dokument.pdf", ziel_pdf)
    return None
