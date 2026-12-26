# FiveHyperion - Profil-Repo

Letzte Aktualisierung: 2026-12-26 04:00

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
