# Förderkurs Mathematik

Materialien für einen Förderkurs Mathematik im ersten Gymnasialjahr: Standortbestimmung,
Module (Theorie), Werkzeugkasten, Übungen und gemischte Übungen. Aus diesem Repository
baut GitHub automatisch eine Website mit einer offenen Seite für Schülerinnen und
Schüler und einer passwortgeschützten Seite für Lehrpersonen.

> **Entwurf.** Konzept und Materialien sind in Arbeit. `SPEC.md` beschreibt alle
> Entscheidungen.

## Schnellstart

```
pip install pyyaml jinja2
python3 build/build.py --pruefen     # Daten prüfen
python3 build/build.py               # alles bauen, Ergebnis in _site/
python3 -m http.server -d _site      # Website unter http://localhost:8000
```

Für das Kompilieren braucht es eine LaTeX-Installation mit `pdflatex` (TeX Live oder
MiKTeX mit deutscher Sprachunterstützung).

## Veröffentlichen

1. Repository auf GitHub anlegen und diesen Inhalt pushen.
2. *Settings → Pages → Source:* **GitHub Actions**.
3. *Settings → Secrets and variables → Actions → New repository secret:*
   Name `LEHRPERSONEN_PASSWORT`, Wert = Passwort für die Lehrpersonenseite.
4. Ein Push auf `main` baut und veröffentlicht alles (der erste Lauf dauert einige Minuten).

## Zugangsanfragen

Lehrpersonen können das Passwort über die offene Seite `zugang.html` anfragen.
In `kurs/config.yaml` unter `zugang`:

- `email`: Adresse für Anfragen. Ohne Formular zeigt die Seite nur diese Adresse.
- `web3forms_key`: Access Key von [web3forms.com](https://web3forms.com) (kostenlos,
  250 Anfragen pro Monat). Den Key dort mit der gewünschten E-Mail-Adresse erstellen und
  im Web3Forms-Dashboard **hCaptcha** aktivieren. Sobald der Key eingetragen ist,
  erscheint auf der Seite ein Formular mit Captcha.

## Wo was steht

| Pfad | Inhalt |
|---|---|
| `kurs/config.yaml` | Kurstitel und Einstellungen der gemischten Übungen |
| `kurs/module.yaml` | Katalog aller Module |
| `kurs/kursplan.yaml` | Beispielkurs: Woche → Modul |
| `module/` | Module der Stränge und des Werkzeugkastens |
| `uebungen/db/` | Aufgaben, eine YAML-Datei pro Strang |
| `vorlagen/modul.tex` | Vorlage für neue Module |
| `foerderkurs.sty` | gemeinsames Layout |
| `build/` | Build-Skripte und Website-Vorlagen |

Ausführliche Hinweise zum Mitwirken stehen auf der Website unter
*Für Lehrpersonen → Mitwirken*.
