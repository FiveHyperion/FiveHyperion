# FiveHyperion - Profil-Repo

Letzte Aktualisierung: 2026-12-31 13:59

Das oeffentliche Repo hinter meinem GitHub-Profil. `README.md` im
Wurzelordner ist die Profilkarte selbst mit dem Link auf meine Webseite; diese Seite erklaert,
wie die Karte entsteht. Regeln: [`../RULES.md`](../RULES.md).

## Aufbau

| Datei | Zweck |
|---|---|
| `README.md` | zeigt `dark_mode.svg` oder `light_mode.svg`, je nach Farbschema, und verlinkt https://fivehyperion.github.io/ |
| `update_profile.py` | holt die Zahlen per GraphQL und schreibt beide Karten; nur Standardbibliothek |
| `dark_mode.svg`, `light_mode.svg` | die Karten; erzeugt, nie von Hand bearbeitet |
| `art_frames.json` | ASCII-Frames des drehenden Portraets, je Farbschema, mit Dauer je Frame |
| `tools/portrait_frames.py` | erzeugt `art_frames.json` aus Fotos; braucht Pillow, laeuft nur lokal |
| `wrapped/wrapped_2026.json` | Meilensteine und Zahlen fuer "2026 Wrapped"; von Hand freigegeben |
| `wrapped/wrapped_2026_*.svg` | der Zeitstrahl und sein Knopf, je dunkel und hell; erzeugt, nie von Hand bearbeitet |
| `tools/wrapped_2026.py` | erzeugt die vier Bilder aus der JSON-Datei; nur Standardbibliothek, laeuft nur lokal |
| `.github/workflows/update.yml` | erneuert die Karten taeglich und committet sie auf `main` |

## Die Karte

- Links das Portraet: die Frames aus `art_frames.json` laufen als
  CSS-Schleife, ohne Skript - so zeigt GitHub sie auch im `<img>`.
- Rechts Steckbrief, Stack und "GitHub Stats": Repos, Beitraege, Stars,
  Follower, Commits und Lines of Code.
- Commits und Lines of Code zaehlt `update_profile.py` selbst ueber die
  Standardzweige aller eigenen Repos (ohne Forks), nur Commits des eigenen
  Kontos. Die Beitragszaehlung von GitHub bliebe fuer private Repos bei 0,
  solange "private contributions" im Profil aus ist.
- Lines of Code lassen Merge-Commits und Commits mit mehr als 20000
  hinzugefuegten Zeilen aus (Importe).
- "Uptime.GitHub" ist das Alter des Kontos.

## 2026 Wrapped

- Unter der Karte klappt ein Knopf (`<details>`) den Zeitstrahl auf: eine
  drehende ASCII-Spirale von Juni bis Dezember, 12 Pixel je Tag. Der orange
  Kern ist an jedem Tag so dick, wie es Commits gab.
- Das `<a name>` um die Bilder ist noetig: ohne es legt GitHub einen Link auf
  die Bilddatei, und der Klick oeffnet das Bild, statt aufzuklappen.
- Gezeigt wird nur eine Auswahl der Projekte; das steht auf dem Knopf und
  oben im Zeitstrahl.
- Stand der Zahlen: 2026-12-31, sie werden nicht taeglich erneuert. Commits
  und Pull Requests zaehlen ueber alle eigenen Repos, auch private.
- "Contributions" ist die Zahl, die GitHub mir angemeldet auf meinem Profil
  zeigt: Commits, Pull Requests, Issues, angelegte Repos und Beitraege in
  fremden Repos. Besucher sehen dort weniger, weil private Beitraege im
  Profil ausgeblendet sind.
- Neu erzeugen: `python tools/wrapped_2026.py`

## Workflow

`.github/workflows/update.yml` laeuft taeglich (Cron `17 4 * * *`, UTC) und
von Hand ueber "Run workflow". Er braucht das Secret `ACCESS_TOKEN`: einen
nur lesenden Token, weil alle uebrigen Repos privat sind. Ohne ihn nimmt das
Skript `GITHUB_TOKEN`, das nur dieses Repo sieht.

## Lokal laufen lassen

```bash
GITHUB_TOKEN=$(gh auth token) python update_profile.py
```

Schreibt `dark_mode.svg` und `light_mode.svg` im aktuellen Ordner.

## Portraet neu erzeugen

```bash
pip install Pillow
python tools/portrait_frames.py "C:/Users/<you>/Pictures/Camera Roll" 6,4,5,7 6,4,7
```

Die erste Liste waehlt Fotos (nach Dateiname sortiert) von nach rechts
gedreht ueber vorn nach links; die zweite die Posen, auf denen der Kopf
ruht. Die Fotos bleiben lokal, ins Repo kommt nur `art_frames.json`.

## Arbeitsplanung

Offene Arbeit und Fehler stehen als Issues (RULES Abschnitt 12), die
Uebersicht im GitHub-Projekt "FiveHyperion" (privat).
