# CHANGELOG - FiveHyperion

Letzte Aktualisierung: 2027-01-01 01:05

Aenderungshistorie, neueste oben. Die taeglichen Commits des Workflows
("chore: refresh profile stats") stehen hier nicht. Die Eintraege bis
2026-12-16 sind aus der Git-Geschichte nachgetragen.

---

## 2027-01-01 01:05 - 2026 Wrapped: Endstand des Jahres

- Was: alle Zahlen nach Mitternacht neu gezaehlt, bis einschliesslich
  2026-12-31: 3.096 Commits, 11.753 Contributions.
- Warum: das Jahr ist zu Ende, die Zahlen bleiben jetzt so.
- Geprueft: Bilder hell und dunkel angesehen; zweimal erzeugt, gleiche
  Dateien.

## 2026-12-31 13:59 - 2026 Wrapped: Hinweis auf die Auswahl, neue Zahlen

- Was: auf dem Knopf und oben im Zeitstrahl steht, dass nur eine Auswahl
  meiner Projekte zu sehen ist; alle Zahlen neu gezaehlt mit Stand
  2026-12-31, der letzte Tag des Jahres ist als Tag ergaenzt.
  "Contributions" ist jetzt die Zahl von GitHub selbst (11.734).
- Warum: niemand soll die 21 Meilensteine fuer alle Projekte halten, und das
  Jahr ist zu Ende.
- Geprueft: Bilder hell und dunkel angesehen; zweimal erzeugt, gleiche
  Dateien; `python -m py_compile` gruen.

## 2026-12-30 01:31 - 2026 Wrapped unter der Karte

- Was: ein Knopf unter der Karte klappt meinen Jahresrueckblick auf, eine
  drehende ASCII-Spirale mit 21 Meilensteinen und den Zahlen des Jahres; neu
  `tools/wrapped_2026.py` und `wrapped/`, `RULES.md` und `docs/README.md`
  nachgezogen.
- Warum: das Jahr 2026 soll auf dem Profil zu sehen sein, ohne private
  Projekte beim Namen zu nennen.
- Geprueft: Bilder hell und dunkel angesehen, in Edge rund 54 Bilder je
  Sekunde; zweimal erzeugt, gleiche Dateien; keine privaten Projektnamen in
  den Bildern.

## 2026-12-26 04:00 - Link auf meine Webseite

- Was: die Karte in `README.md` ist anklickbar, darunter steht der Link auf
  https://fivehyperion.github.io/; `docs/README.md` nachgezogen.
- Warum: die Webseite ist online und soll vom Profil aus erreichbar sein.
- Geprueft: Seite antwortet mit 200; `python -m py_compile` gruen; Karten
  unveraendert.

## 2026-12-19 22:01 - Regeln, Doku, Vorlagen und Arbeitsplanung

- Was: `RULES.md`, `docs/README.md`, `docs/CHANGELOG.md`, `LICENSE`,
  `.github/ISSUE_TEMPLATE/` und `.github/pull_request_template.md` neu;
  die Arbeit steht als Issues #1 bis #20 in zwei Meilensteinen, mit Tafel.
  Auf GitHub: nur Squash-Merge, Zweige nach dem Merge loeschen, Regelsatz
  "main schuetzen", Themen und Beschreibung, nur noch die fuenf Labels.
- Warum: das Repo soll so gepflegt sein wie die anderen; die Karte selbst
  aendert sich nicht.
- Geprueft: Issues und Tafel zurueckgelesen, 0 Abweichungen;
  `python -m py_compile` gruen; `README.md` unveraendert.

## 2026-12-19 21:43 - Geschichte bereinigt

- Was: in den eigenen Commits die Autor-Adresse durch die noreply-Adresse
  ersetzt und ein Beispieldatum im Kommentar zu `BIRTHDAY` in
  `update_profile.py` durch `date(YYYY, M, D)`; Force-Push auf `main`.
- Warum: das Repo ist oeffentlich; private Angaben gehoeren nicht hinein.
- Geprueft: jeder alte Commit mit dem neuen verglichen - Zeitpunkte, Namen
  und Betreffs gleich, einziger Unterschied die eine Kommentarzeile; auf
  GitHub nur noch noreply-Adressen.

## 2026-12-16 16:14 - Schnelle Drehung mit Pausen

- Was: der Kopf dreht schnell und ruht rechts, in der Mitte und links
  (`tools/portrait_frames.py`, `art_frames.json`, `update_profile.py`).
- Warum: aus dem Commit 0926586 nicht ersichtlich.
- Geprueft: aus dem Commit nicht ersichtlich.

## 2026-12-16 16:09 - Portraet dreht langsamer

- Was: 9 s pro Runde (`tools/portrait_frames.py`, `art_frames.json`).
- Warum: aus dem Commit 23dd203 nicht ersichtlich.
- Geprueft: aus dem Commit nicht ersichtlich.

## 2026-12-16 16:01 - Drehendes ASCII-Portraet

- Was: `tools/portrait_frames.py` erzeugt aus Webcam-Fotos die Frames in
  `art_frames.json`; `update_profile.py` spielt sie als CSS-Schleife ab.
- Warum: das Portraet soll den Kopf drehen; die Fotos bleiben lokal.
- Geprueft: aus dem Commit 3ae58ab nicht ersichtlich.

## 2026-12-16 10:19 - Lines of Code ohne Merge-Commits und Importe

- Was: `update_profile.py` laesst Merge-Commits und Commits mit mehr als
  20000 hinzugefuegten Zeilen aus.
- Warum: Merge-Commits wiederholen den Diff ihres Pull Requests, grosse
  Commits sind Importe; beides ist keine eigene Arbeit (Issue #6).
- Geprueft: aus dem Commit f565572 nicht ersichtlich.

## 2026-12-16 09:52 - Profil-README mit Portraet und Live-Stats

- Was: `README.md`, `update_profile.py`, `dark_mode.svg`, `light_mode.svg`
  und der Workflow `.github/workflows/update.yml`.
- Warum: eine Profilkarte mit Steckbrief und aktuellen Zahlen.
- Geprueft: aus dem Commit 693df3c nicht ersichtlich.
