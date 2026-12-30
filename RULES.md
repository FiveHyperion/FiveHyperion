# Regelwerk - FiveHyperion (RULES.md)

Letzte Aktualisierung: 2026-12-30 01:31
Autor: FiveHyperion

---

## 0. Geltungsbereich

- Diese Regeln gelten fuer das gesamte Repository `FiveHyperion/FiveHyperion`,
  das oeffentliche Profil-Repo.
- Uebergeordnet: das Regelwerk im privaten Meta-Repo Projekte. Diese Datei
  konkretisiert es: sie darf verschaerfen und ergaenzen, aber nicht
  aufweichen.
- Bei Konflikten zwischen einer Einzelaufgabe und diesen Regeln gelten die
  Regeln. Im Zweifel wird nachgefragt, nicht angenommen.

---

## 1. Oberste Regel

**Das Repo ist oeffentlich: nichts Privates kommt hinein, weder in Dateien
noch in Commits noch in Issues.**

- Keine private Mailadresse, kein Geburtsdatum, keine Fotos, keine lokalen
  Pfade mit Benutzernamen, keine Namen oder Inhalte privater Repos.
- Commits nur mit der noreply-Adresse von GitHub (im Klon gesetzt mit
  `git config user.email`).
- Was auf der Profilkarte steht, ist bewusst gewaehlt; neue Angaben ueber
  mich kommen nur nach ausdruecklicher Entscheidung dazu.
- "2026 Wrapped" nennt nur Projekte beim Namen, die auf
  https://fivehyperion.github.io/ stehen oder ein oeffentliches Repo haben;
  alle anderen kommen ohne Projektnamen vor (entschieden am 2026-12-30).
- Refactoring veraendert nur Struktur und Lesbarkeit, nie das Verhalten - es
  sei denn, eine Verhaltensaenderung ist ausdruecklich beauftragt.

---

## 2. Zeichen und Formatierung

- **Code:** nur ASCII in Bezeichnern, Kommentaren und Dateinamen. Ausnahme:
  das Linienzeichen `U+2500` in `update_profile.py`, das die Trennlinien der
  Karte zeichnet; es steht nur in Zeichenketten fuer die Ausgabe.
- **Doku, Commits und Issues:** Umschreibung ae, oe, ue, ss; einheitlich.
- In der Doku keine weiteren Sonderzeichen: `-` statt Gedankenstrich, gerade
  `"` statt typografischer Anfuehrungszeichen, `->` statt Pfeilzeichen.
- Keine Emojis - nirgends, auch nicht in Commit-Nachrichten.
- Pruefung: von Hand (es gibt noch keinen Zeichenpruefer).

---

## 3. Benennung

- Sprechende Namen, keine kryptischen Abkuerzungen.
- Sprache der Bezeichner und Kommentare im Code: Englisch, wie bisher.
- Datei- und Ordnernamen: `snake_case`, ohne Leerzeichen und Umlaute.
- Einmal gewaehlte Konventionen werden nicht spontan geaendert.

---

## 4. Architektur

- `update_profile.py` holt die Zahlen per GraphQL von GitHub und schreibt
  `dark_mode.svg` und `light_mode.svg`. `README.md` zeigt je nach Farbschema
  eine der beiden Karten.
- `tools/portrait_frames.py` erzeugt `art_frames.json` (die ASCII-Frames des
  Portraets) lokal aus Fotos; `update_profile.py` liest nur diese Datei.
- `tools/wrapped_2026.py` erzeugt lokal aus `wrapped/wrapped_2026.json` den
  Zeitstrahl "2026 Wrapped" und seinen Knopf; `README.md` klappt ihn unter der
  Karte auf. Der Workflow fasst ihn nicht an.
- Details in [`docs/README.md`](docs/README.md).

---

## 5. Abhaengigkeiten und Umgebung

- Laufzeit: Python 3.12 im Workflow.
- `update_profile.py` nutzt nur die Standardbibliothek und bleibt so.
- `tools/portrait_frames.py` braucht Pillow und laeuft nur lokal, nie im
  Workflow.
- GitHub: der Workflow braucht das Secret `ACCESS_TOKEN` (ein nur lesender
  Token, weil alle uebrigen Repos privat sind); ohne es faellt er auf
  `GITHUB_TOKEN` zurueck und sieht nur dieses Repo.

---

## 6. Verifikation

- Es gibt keine Tests. Pruefung vor einem Merge:
  `python -m py_compile update_profile.py tools/portrait_frames.py
  tools/wrapped_2026.py` und ein
  lokaler Lauf von `update_profile.py` (siehe `docs/README.md`), danach die
  beiden SVGs ansehen.
- Automatisch: der Workflow `.github/workflows/update.yml` laeuft taeglich;
  ein fehlgeschlagener Lauf ist ein Fehler.
- Eine Pflicht-Pruefung vor dem Merge gibt es nicht (siehe Abschnitt 9).

---

## 7. Dokumentation

- Sprache: Deutsch, Ich-Form aus Sicht des Autors.
- Struktur:

```
RULES.md                 dieses Regelwerk
README.md                die Profilkarte und "2026 Wrapped" (zeigt GitHub auf dem Profil)
LICENSE                  alle Rechte vorbehalten
wrapped/                 Daten und Bilder fuer "2026 Wrapped"
docs/
  README.md              Einstieg: Zweck, Aufbau, lokal laufen lassen
  CHANGELOG.md           Aenderungshistorie, neueste oben
.github/
  workflows/update.yml   taegliche Erneuerung der Karten
  ISSUE_TEMPLATE/        Vorlagen fuer die Issues
  pull_request_template.md
```

- `README.md` im Wurzelordner bleibt die Profilkarte; alle Doku steht in
  `docs/`.
- Code und Doku werden im selben Arbeitsschritt geaendert. Jede Doku-Datei
  traegt "Letzte Aktualisierung".
- Eine ROADMAP, FEATURES.md und BUGS.md gibt es nicht: offene Arbeit und
  Fehler stehen als Issues (Abschnitt 12).

---

## 8. Changelog

- Jede relevante Aenderung steht in `docs/CHANGELOG.md`, Zeitstempel
  `JJJJ-MM-TT HH:MM`, neueste oben.
- Die taeglichen Commits des Workflows stehen dort nicht.

---

## 9. Git und GitHub

- `main` ist der stabile Stand. Gearbeitet wird auf einem Branch je Aufgabe
  (`<art>/<kurz-beschreibung>`), gemergt per Pull Request.
- **Ausnahme:** der Workflow committet die neuen Karten direkt auf `main`
  ("chore: refresh profile stats", als `github-actions[bot]`).
- Commit-Nachrichten kurz und sachlich, Deutsch, mit Praefix wie bisher
  (`feat:`, `fix:`, `docs:`, `chore:`).
- KI-Attribution in Commits, PRs und Issues: nicht erwuenscht. Es gibt keine
  Commits mit einer solchen Zeile.
- **Geschichte:** Am 2026-12-19 wurde sie einmal neu geschrieben: die
  Autor-Adresse der eigenen Commits auf die noreply-Adresse und ein
  Beispieldatum in einem Kommentar ersetzt; Inhalt und Zeitpunkte blieben
  gleich, alle Hashes bis `55b7095` sind neu. Danach wird `main` nicht mehr
  umgeschrieben.
- **Das Repository auf GitHub** (eingestellt am 2026-12-19): nur
  Squash-Merge, der Titel des Pull Requests wird der Commit; Zweige werden
  nach dem Merge automatisch geloescht; der Regelsatz "main schuetzen"
  sperrt Force-Push und Loeschen auf `main`. Eine Pflicht-Pruefung vor dem
  Merge gibt es bewusst nicht, weil es keine Tests gibt und der Workflow
  direkt auf `main` committet.
- Labels gibt es nur die fuenf aus Abschnitt 12, dazu Themen-Stichwoerter
  am Repo.
- `LICENSE` im Wurzelordner: alle Rechte vorbehalten.

---

## 10. Sicherheit, Daten, Hygiene

- **Keine Secrets im Repository.** Tokens stehen nur als GitHub-Secrets und
  werden im Workflow als `secrets.*` gelesen.
- Wird ein Secret doch committet: sofort widerrufen, dann entfernen. Das
  alte Secret gilt als oeffentlich.
- Die Fotos fuer das Portraet bleiben lokal; ins Repo kommen nur die
  ASCII-Frames in `art_frames.json`.
- Beispielbefehle nutzen Platzhalter (`C:/Users/<you>/...`), keine echten
  Pfade.

---

## 11. Projektspezifische Regeln

- `dark_mode.svg` und `light_mode.svg` werden erzeugt, nie von Hand
  bearbeitet - der naechste Lauf ueberschreibt sie.
- `wrapped/wrapped_2026_*.svg` entstehen nur mit `tools/wrapped_2026.py`.
- `art_frames.json` entsteht nur mit `tools/portrait_frames.py` - so bleibt
  nachvollziehbar, wie die Frames entstehen.
- Die Karte zaehlt nur eigene Arbeit: Lines of Code ohne Merge-Commits und
  ohne Commits mit mehr als 20000 hinzugefuegten Zeilen (Importe) - sonst
  zaehlen Merges doppelt und fremder Code mit.

---

## 12. Arbeitsplanung mit GitHub-Issues (festgelegt am 2026-12-19)

- **Jede Arbeit hat ein Issue.** Die Ebenen, jede als Sub-Issue an der
  naechsthoeheren:
  - **Epic** (Label `epic`): ein grosses Vorhaben. Ziel, Umfang, Abgrenzung.
  - **Feature** (Label `feature`): ein Baustein des Profils. Ziel, Umfang,
    Abgrenzung; Quelle ist der Code und `docs/CHANGELOG.md`.
  - **User Story** (Label `user-story`): ein Ziel aus Nutzersicht, im Titel
    "Als ... moechte ich ..., damit ...", mit Beschreibung,
    Akzeptanzkriterien, Story Points und Prioritaet.
  - **Work Item** (Label `work-item`): ein konkreter Schritt unter einer
    Story, mit Bereich und Aufwand.
  - **Bug** (Label `bug`, Titel `BUG-<Nr>: ...`): das Issue ist das
    Register; haengt am betroffenen Feature und traegt den Meilenstein des
    Sprints, in dem er gefunden wurde.
- Alle Issues sind `FiveHyperion` zugewiesen. Stories, Work Items und Bugs
  tragen den Meilenstein ihres Sprints ("Sprint 1 - Profil-README",
  "Sprint 2 - Arbeitsplanung und Repo-Pflege"); Epics und Features haben
  keinen. Ein Meilenstein wird geschlossen, wenn alle seine Issues zu sind.
- **Aufwand:** Jedes Work Item und jeder Bug hat die Tabelle "geschaetzt /
  tatsaechlich". Geschaetzt wird beim Anlegen, der tatsaechliche Aufwand
  direkt nach dem Merge eingetragen; Story, Feature und Epic tragen die Summe
  ihrer Kinder. Ein Bug traegt keine eigene Zeit, sie steckt im Work Item,
  das ihn behebt.
- Fuer die nachgetragenen Issues (#1 bis #11) ist der Aufwand aus den
  Zeitstempeln rekonstruiert: Beginn ist der vorige eigene Commit (hoechstens
  2 h davor); Commits des Workflows zaehlen nicht als Beginn; Abstaende ueber
  2 h gelten als Pause; ein einzelner Commit nach einer Pause ist "nicht
  rekonstruierbar".
- **Story Points** aus dem Aufwand: bis 1 h = 1, 2 h = 2, 4 h = 3, 8 h = 5,
  16 h = 8, darueber 13.
- **Wer was fuehrt:** Issues fuehren Planung, Status und Aufwand.
  Begruendungen und Entscheidungen stehen in der Doku.
- Ein Pull Request verlinkt die Issues, die er erledigt, mit `Closes #<Nr>`
  - je Issue eine Zeile.
- Vorlagen: `.github/ISSUE_TEMPLATE/` (Epic, Feature, User Story, Work Item,
  Bug; leere Issues sind abgeschaltet) und `.github/pull_request_template.md`.
- **Uebersicht:** das GitHub-Projekt "FiveHyperion" (Projekt 6, privat), mit
  dem Repo verknuepft, als Kopie der Vorlage-Tafel. Felder: Status (Todo /
  In Progress / Done), "Geschaetzt (min)", "Tatsaechlich (min)". Alle sechs
  Ablaeufe sind an: ein neuer Eintrag wird Todo, ein geschlossener Done,
  Sub-Issues kommen mit ihrem Parent hinein.

---

## 13. Arbeitsweise bei Unklarheiten

- Lieber eine Rueckfrage als eine Annahme.
- Vor groesseren Umbauten erst Ist-Stand und Plan dokumentieren.

---

## 14. Definition of Done

Eine Aenderung ist fertig, wenn:

- [ ] das Verhalten nachweislich gleich ist (Refactoring) oder die neue
      Funktion lokal gelaufen ist und die Karten stimmen,
- [ ] die Pruefungen aus Abschnitt 6 gruen sind,
- [ ] die Zeichenregel eingehalten ist,
- [ ] keine Secrets und keine privaten Daten im Diff und in den Commits
      stehen (Autor-Adresse: noreply),
- [ ] Doku und "Letzte Aktualisierung" nachgezogen sind,
- [ ] der CHANGELOG-Eintrag gesetzt ist,
- [ ] jedes erledigte Issue mit `Closes #<Nr>` im Pull Request steht und nach
      dem Merge den tatsaechlichen Aufwand traegt (Abschnitt 12).
