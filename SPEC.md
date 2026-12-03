# Specification: foerderkurs-mathematik

Status: draft for review, December 2026. This document collects all decisions
made so far. It is the reference for building the repository and website and
for anyone continuing the work.

All student- and teacher-facing material is in **German**. This spec is in
English because it is a technical document.

---

## 1. Purpose and scope

A support course in mathematics for first-year Gymnasium students who lack
foundations from lower secondary school (Sek I), as groundwork for the basic
mathematical competencies (BfKA). The repository contains all course
materials and builds a static website from them.

In scope: entry and progress assessment, course modules (theory), exercises,
mixed practice sets, an example course plan, teacher documentation.
Out of scope for now: see section 10.

## 2. Course format

| | |
|---|---|
| Duration | 32 weeks, one 45-minute lesson per week |
| Class size | max. 24, ideally 16 |
| Lesson structure | teacher input 10–15 min (one module), rest is practice |
| Differentiation | every module is taught to the whole class; individual practice follows the student's profile |
| Assessments | Standortbestimmung in weeks 1 and 30 (required), weeks 12 and 21 (optional) |
| Course title | working title «Förderkurs Mathematik», defined once in `kurs/config.yaml` |

## 3. The grid: strands and levels

| Strand | Title |
|---|---|
| 1 | Zahlen und Stellenwert |
| 2 | Operationen und Rechenreihenfolge |
| 3 | Brüche |
| 4 | Proportionalität und Prozent |
| 5 | Terme |
| 6 | Gleichungen |
| 7 | Funktionen und Graphen |
| 8 | Geometrie und Grössen |
| 9 | Sprache und Mathematik (applied problems) |

| Level | Title | Meaning |
|---|---|---|
| A | Grundlagen | meaning and number sense |
| B | Rechnen mit Zahlen | procedures with concrete numbers |
| C | Rechnen mit Variablen | the same ideas with letters |
| D | Vertiefung | parameters, structure (not used in the first run) |

Levels describe **abstraction, not difficulty**. A field is strand + level,
e.g. `3B`. Within a field, exercises have a difficulty of 1–3 (★–★★★).

Scope per component:

| Component | Strands | Levels |
|---|---|---|
| Standortbestimmung | 1–7, 9 | A, B |
| Modules | 1–9 | mainly A–C |
| Exercises | 1–9 | A–C |
| Example course | 1–7, 9 | — |

Strand 8 (geometry) has modules and exercises for self-study but is not part
of the Standortbestimmung or the example course.

## 4. Modules

Modules are short theory units: in class a ~10-minute input, but written so
that students can **work through them on their own**. The student website
offers all of them for free download.

### 4.1 Strand modules

Basis = part of the example course. Optional = in the pool.

| ID | Title | Level | Basis |
|---|---|---|---|
| 1.1 | Dezimalzahlen verstehen | A | ✓ |
| 1.2 | Runden und Überschlagen | B | ✓ |
| 1.3 | Zehnerpotenzen | C | |
| 2.1 | Rechenreihenfolge und Klammern (incl. computer notation `x^2`, `/`) | B | ✓ |
| 2.2 | Negative Zahlen | A/B | ✓ |
| 2.3 | Was Operationen bedeuten | A | |
| 2.4 | Quadrate und Wurzeln | B/C | ✓ |
| 3.1 | Brüche als Zahlen | A | ✓ |
| 3.2 | Rechnen mit Brüchen | B | ✓ |
| 3.3 | Bruch, Dezimalzahl, Prozent | B | |
| 3.4 | Brüche mit Variablen | C | |
| 4.1 | Multiplikativ denken | A/B | ✓ |
| 4.2 | Prozentrechnen | B | ✓ |
| 4.3 | Wachstumsfaktor und umgekehrt proportional | C | |
| 5.1 | Was ist eine Variable? (incl. substituting values) | A/C | ✓ |
| 5.2 | Terme umformen | B/C | ✓ |
| 5.3 | Binomische Formeln | C | ✓ |
| 6.1 | Gleichungen lösen | B | ✓ |
| 6.2 | Klammern und Brüche | C | ✓ |
| 6.3 | Formeln umstellen | C | |
| 7.1 | Graphen lesen | A/B | ✓ |
| 7.2 | Tabelle, Graph, Gleichung | C | ✓ |
| 8.1 | Einheiten umrechnen | A/B | |
| 8.2 | Umfang, Fläche, Volumen | B | |
| 8.3 | Pythagoras | C | |
| 8.4 | Ähnlichkeit und Massstab | C | |
| 9.1 | Sachaufgaben mit Grössen | B | ✓ |
| 9.2 | Sachaufgaben mit Gleichungen | C | ✓ |

Total: 28 strand modules (plus 12 toolkit modules = 40), 18 in the example course (16 basic + 2.4 and 5.3).

### 4.2 Toolkit modules (Werkzeugkasten)

| ID | Group | Title |
|---|---|---|
| E1 | Einstieg | Warum dieser Kurs? |
| L1 | Lernen | Lücke statt Talent |
| L2 | Lernen | Wirksam lernen |
| L3 | Lernen | Sich realistisch einschätzen |
| L4 | Lernen | Fehler einordnen, Prüfungen vorbereiten |
| D1 | Darstellung | Sauber schreiben (legible digits and signs, layout) |
| D2 | Darstellung | Das Gleichheitszeichen |
| S1 | Sprache | Wörter und Übersetzungsfallen (**trilingual**: Deutsch, Englisch, Formelsprache) |
| S2 | Sprache | Vom Text zur Gleichung |
| S3 | Sprache | Von der Mathematik zurück zum Text |
| P1 | Problemlösen | Einfache Heuristiken |
| P2 | Problemlösen | Fortgeschrittene Heuristiken |

S1 is the only place where English appears: a table «Deutsch | Englisch |
Formelsprache» plus a box on English-specific traps (*three times more than*,
*billion*, `1,000`, `÷`/`×`, *of*). Reason: English immersion classes take
the same course, and many students use English online resources.

### 4.3 Module handout template

Each module is one LaTeX file producing a student and a teacher version.
Target length 2–4 pages. Sections in order:

1. Title, ID, goal box «Ich kann …»
2. «Wann hilft mir dieses Modul?» (one or two sentences, for self-study)
3. Einstieg (prediction or cognitive conflict)
4. Merke (core idea)
5. Beispiele, each contrasting a correct and an incorrect version
6. Andere Schreibweisen (where relevant)
7. Übungen (3–5, with answer space)
8. Wozu brauche ich das? (strand modules) / Auch in anderen Fächern (toolkit)
9. Exit-Frage
10. Kurzlösungen (student version, last page)

Teacher boxes («Für die Lehrperson»: 10-minute outline, expected answers,
typical errors, links to assessment items) and full solutions appear only
in the teacher version.

## 5. Standortbestimmung

- 16 items: strands 1–7 and 9, levels A and B, **one item per cell**,
  each targeting the most informative misconception of that cell.
- Must fit into 45 minutes. No calculator.
- **Four parallel versions** (1 Aug, 2 Nov, 3 Feb, 4 May): identical
  structure and skills, different numbers and wording or equivalent items.
  One source file, version chosen by `\version{1..4}`.
- Scoring per item: 2 sicher, 1 teilweise, 0 nicht gelöst. Per strand the
  *Bruchstelle* is the lowest level not solved securely.
- Teacher version contains solutions and interpretation notes
  («Interpretation:» = which misconception an error indicates).
- Source: `standortbestimmung/standortbestimmung.tex`. Version-dependent
  content via `\nachVersion{V1}{V2}{V3}{V4}` (abbreviated `\nv`); items are
  labelled by field with `\feldaufgabe{3A}`, interpretation notes with
  `\deutung{…}` inside `solution`. A scoring sheet (8 strands × A/B,
  Bruchstelle column) is the last page.

  | Field | Item (target misconception) |
  |---|---|
  | 1A | order decimals; number halfway between («more digits = bigger») |
  | 1B | round to 2 decimals; plausible estimate (truncating, place value) |
  | 2A | bigger/smaller than N without calculating («multiplying makes bigger») |
  | 2B | order of operations, powers, negatives |
  | 3A | compare fractions; complete an equivalent fraction |
  | 3B | four fraction operations (adding numerators and denominators) |
  | 4A | unit price; recipe scaling (additive thinking) |
  | 4B | percentage of an amount; percent up and back down (base value) |
  | 5A | matchstick pattern → term; compare n+a with bn (variable as fixed number) |
  | 5B | simplify terms (2a+3b = 5ab, a²+a² = a⁴) |
  | 6A | missing number box; compensation statement («=» as result) |
  | 6B | three linear equations incl. 3x = 0 |
  | 7A | read coordinates incl. a point on an axis |
  | 7B | distance–time graph (height vs. steepness) |
  | 9A | «times as many» in both directions (keyword strategy) |
  | 9B | verbal expressions → one calculation (structure, order) |
- A progress template (`kurs/fortschritt.tex`, 2 landscape pages): page 1
  «Mein Fortschritt» for each student (A/B points and Bruchstelle per strand
  for all four versions, goal and reflection lines); page 2 «Klassenübersicht»
  for the teacher (Bruchstelle per strand and version, 20 rows). Teachers keep
  this themselves; no student data in the repository or on the website.
- A strand overview (`kurs/uebersicht.tex`, 2 landscape pages): every field
  with a typical requirement, an example and the matching modules, plus the
  toolkit and Niveau D.

## 6. Exercises and mixed sets

### 6.1 Exercise database

One YAML file per strand in `uebungen/db/`. Each exercise:

```yaml
- id: 3B-03          # field + running number, never reused
  modul: "3.2"       # required: the module it practises
  stufe: 2           # difficulty 1–3
  typ: Routine       # Routine | Verständnis | Fehlersuche | Umkehrung | Text | Check
  bruecke: 3C-01     # optional: partner exercise on the next level
  quelle: eigene     # origin and licence of collated material
  raum: 3            # answer space in cm
  aufgabe: |         # LaTeX (exam class)
  loesung: |         # short answer
  weg: |             # optional full solution (teacher version)
  fehler:            # optional typical errors with hints
    - antwort: '...'
      hinweis: '...'
```

Target for the first run: 10–15 exercises per field, strands 1–9,
levels A–C (about 27 fields, 300–400 exercises). Collated material is
normalised to the course conventions (section 8).

Status (December 2026): all 27 fields have 10–11 exercises (275 in total),
in all six types and difficulties 1–3. Exercises must not repeat a formula
from the Standortbestimmung (see 9.2, overlap check).

Generated per field: one exercise sheet (student version with short answers,
teacher version with full solutions).

### 6.2 Mixed sets

- From **week 6** of the example course, one set per week in **two
  versions** (A and B).
- 6–8 items, about 15–20 minutes.
- Items drawn from all **strand modules taught up to that week** according
  to `kursplan.yaml`. Optional alternatives (weeks 12 and 21) are not used.
- Weighting: about half from the three most recent strand modules, the rest
  from earlier ones (spaced repetition). Levels A–C.
- Random order, **no strand labels or IDs** on the student version; IDs
  appear in the teacher version.
- Deterministic: fixed seed per week and version, so «Mix 12A» is always the
  same set.
- Status: additional practice in class, optionally homework.

## 7. Example course (`kurs/kursplan.yaml`)

The single source for the course order. The plan page on the website and the
mixed sets are generated from it. Modules themselves contain no week number.

| Week | Content |
|---|---|
| 1 | **Standortbestimmung 1** (Aug) |
| 2 | E1 + L1 (15 min combined) |
| 3 | D2 Das Gleichheitszeichen |
| 4 | 1.1 Dezimalzahlen verstehen |
| 5 | 2.2 Negative Zahlen |
| 6 | 2.1 Rechenreihenfolge und Klammern |
| 7 | L2 Wirksam lernen |
| 8 | 3.1 Brüche als Zahlen |
| 9 | 3.2 Rechnen mit Brüchen |
| 10 | 5.1 Was ist eine Variable? |
| 11 | 5.2 Terme umformen |
| 12 | **Standortbestimmung 2** (Nov) *or* 3.3 Bruch, Dezimalzahl, Prozent |
| 13 | L3 Sich realistisch einschätzen |
| 14 | 6.1 Gleichungen lösen |
| 15 | D1 Sauber schreiben |
| 16 | 6.2 Klammern und Brüche |
| 17 | S1 Wörter und Übersetzungsfallen |
| 18 | 9.2 Sachaufgaben mit Gleichungen |
| 19 | L4 Fehler einordnen, Prüfungen vorbereiten |
| 20 | 1.2 Runden und Überschlagen |
| 21 | **Standortbestimmung 3** (Feb) *or* S3 Von der Mathematik zurück zum Text |
| 22 | 2.4 Quadrate und Wurzeln |
| 23 | 5.3 Binomische Formeln |
| 24 | 4.1 Multiplikativ denken |
| 25 | 4.2 Prozentrechnen |
| 26 | P1 Einfache Heuristiken |
| 27 | 7.1 Graphen lesen |
| 28 | 7.2 Tabelle, Graph, Gleichung |
| 29 | 9.1 Sachaufgaben mit Grössen |
| 30 | **Standortbestimmung 4** (May) |
| 31 | Abschluss: compare profiles, recommendations for self-study |
| 32 | Reserve |

Teachers may select differently from the module pool; the plan is an example.

## 8. Conventions

**Language:** German, Swiss orthography (ss, never ß). Students addressed
with *Sie*. Paired forms («Schülerinnen und Schüler»). Teacher-facing website
pages (Lehrpersonen, Mitwirken, Zugang, the teacher hint in the student page
footer) use the informal *du*.

**Notation:**
- decimal point, not comma (`0.45`); times with a colon (`8:15 Uhr`)
- multiplication dot between a number and a parenthesis: `3 \cdot (x + 4)`
- a leading negative number in a product or quotient in parentheses:
  `(-2) \cdot (a - 5)`, `(-15) \geteilt 3`
- division as a colon with `\geteilt`; points as `\pkt{3}{-2}` → (3 | −2)
- one standard notation, but «Andere Schreibweisen» boxes show alternatives
  students meet in videos, AI tools and English sources

**LaTeX:**
- `exam` class, shared style `foerderkurs.sty`, `pdflatex`,
  `babel` with `nswissgerman`
- one source file per document; solutions and teacher boxes shown by a
  single line `\printanswers` near the top (commented out by default)
- `\printanswers` must come **before** `\usepackage{foerderkurs}`
- the module catalog `kurs/module.yaml` holds ID, title, level and whether a
  module is part of the example course, also for modules not yet written;
  each module file only names its ID and a one-line description:

  ```latex
  % @id: 3.2
  % @kurz: Gleichnamig machen, multiplizieren, dividieren
  ```
- short answers: `\kurz{…}` after each exercise, printed by `\kurzloesungen`
  at the end of the student version
- parallel versions: `\version{n}` in the preamble, `\nachVersion{…}{…}{…}{…}`
  in the text
- parts in columns: `\begin{teile}(3) \part … \end{teile}` (package
  `tasks`), numbered row by row; `\begin{teile}[after-item-skip=2.5ex](3)`
  for fractions. Single-column parts use the normal `parts` environment.

## 9. Repository and website

### 9.1 Structure

```
foerderkurs-mathematik/
├── SPEC.md
├── README.md
├── foerderkurs.sty
├── kurs/            config.yaml, module.yaml, kursplan.yaml,
│                    konzept.tex, uebersicht.tex, fortschritt.tex
├── standortbestimmung/   standortbestimmung.tex
├── module/
│   ├── strang/      1-1_Dezimalzahlen.tex, …
│   └── werkzeug/    E1_Warum.tex, L1_Luecke.tex, …
├── vorlagen/        modul.tex (template for new modules)
├── uebungen/db/     exercises, one YAML file per strand
├── build/           build.py, daten.py, latex.py, blaetter.py,
│                    vorlagen/ (HTML templates, CSS)
└── .github/workflows/website.yml
```

### 9.2 Build

- GitHub Action on every push to `main`: install TeX Live and Python
  (PyYAML), validate the exercise database, compile all documents in both
  versions, generate exercise sheets and mixed sets, generate standalone
  `.tex` downloads (with `foerderkurs.sty` inlined), render the HTML pages,
  encrypt the teacher page, publish to GitHub Pages.
- Fails visibly if validation or compilation fails.
- Overlap check (`build/ueberschneidung.py`, also run by every build): warns
  when a module or exercise repeats a formula from any Standortbestimmung
  version (solutions and short answers are ignored).
- Runs locally with the same command for testing (`python3 build/build.py`,
  output in `_site/`); locally the teacher page is not encrypted.
- Build fails if the password secret is missing, so the teacher page is
  never published unencrypted.
- Course title from `kurs/config.yaml` is injected into LaTeX and HTML.

### 9.3 Student page (open)

Simple, German, mobile-friendly, light and dark mode. Student PDFs only
(with short answers), no `.tex`, no full solutions.

- short introduction: how to use the material on your own
- **Module nach Strang:** per strand the modules plus exercise sheets for
  levels A, B, C
- **Werkzeugkasten:** toolkit modules by group
- **Gemischte Übungen:** mixed sets by week (A and B)

### 9.4 Teacher page (password)

Encrypted with StatiCrypt; password stored as GitHub secret
`LEHRPERSONEN_PASSWORT`, never in the repository. The password only deters
casual access: everything is public in the repository anyway.

- Kurskonzept, example course plan, strand overview, progress template
- Standortbestimmung versions 1–4
- every module, exercise sheet and mixed set as student PDF, teacher PDF
  and standalone `.tex`
- `foerderkurs.sty` as a separate download

- link to the GitHub repository (`repository` in `kurs/config.yaml`)

### 9.4a Access page (`zugang.html`, open)

Explains the teacher area and how to request the password. Linked from the
student page footer and from the password prompt. If `zugang.web3forms_key`
is set in `kurs/config.yaml`, the page shows a request form (name, e-mail,
school, message) sent via Web3Forms with hCaptcha; otherwise it shows the
e-mail address from `zugang.email`.

### 9.4c Impressum (`impressum.html`, open)

Linked in the footer of every page. Fields come from `impressum` in
`kurs/config.yaml` (verantwortlich, institution, adresse with `|` as line
break, email, lizenz); empty fields show «[bitte ergänzen]» in red. Fixed
sections: Haftung, Urheberrecht und Lizenz, Datenschutz (GitHub Pages hosting,
Google Fonts, Web3Forms + hCaptcha for access requests, StatiCrypt «Angemeldet
bleiben» in local storage; no cookies, no tracking).

### 9.4b Visual design

Solid dark-blue header with a coloured band. Four colours by role, used
consistently: modules blue, exercise sheets red, mixed sets green, short
answers orange. No grid background. One typeface (Atkinson Hyperlegible),
light and dark mode.

### 9.5 Collaboration page («Mitwirken»)

Part of the teacher area: repository structure, compiling locally with the
shared style file, exercise YAML format, conventions, how to propose changes
via pull request.

## 10. Later / out of scope

- Student course feedback (likely via a school form tool, so responses stay
  off GitHub)
- English version of the course, decided after the first run
- Level D content; review of A–C coverage after the first run
- Year-2 schoolwide assessment (separate project)
- Selection procedure (Check S3 vs. own assessment): undecided; the
  Standortbestimmung is used in week 1 either way

## 11. Open points

- Timing of the Standortbestimmung (45 min) to be confirmed in the first run
- Final weighting rule for mixed sets
- Sources of existing exercise material to collate
- Course title (working title for now)
- Impressum details and licence (placeholders in `kurs/config.yaml`)
