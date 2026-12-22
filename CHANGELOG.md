# Changelog – Für Aaron – 30

Meilensteine der Geburtstagsseite als Git-Tags (`v0.x.y`). Aufbau angelehnt an
[Keep a Changelog](https://keepachangelog.com/de/1.1.0/), Versionen folgen
SemVer. Jede Version nennt ihre Commits in Klammern.

## [0.6.0] – 2026-12-22

### Hinzugefügt
- KI-Bilder „Aaron verkauft sie“ für drei Soßen; im Soßen-Fokus wechselt ein
  Button zwischen Produktfoto und KI-Bild (mit Hinweis „KI-Bild“), in der Liste
  erscheint ein Badge „Aaron“ (`b658487`).
- Generator `tools/gen_aaron_verkauf_local.py` (mflux/FLUX.3 Image Klein) und
  Manifest `aaron-verkauf/index.json` (`b658487`), README-Abschnitt dazu
  (`b658487`, `cc98a3d`).
- Mobiler Feinschliff: Safe-Area-Abstände, `100dvh`, 44-px-Tapziele,
  „Tippe“-Hinweis auf Touch-Geräten (`b658487`).

### Geändert
- `.gitignore`: privater Arbeitsordner `privat/` ausgeschlossen (`0a6cb02`).

## [0.5.0] – 2026-12-22

### Hinzugefügt
- Listenansicht mit Mini-Produktfotos, Fokusfalle und ESC zum Schließen (`f33480c`).
- Direktlinks (`#slug`, Token-Alias, `#ISO3`, `#ISO3-n`), Hash-Spiegelung beim
  Soßenwechsel und Kumulierte-Scoville-Anzeige in Kopfzeile und Fokus
  (`736a826`).
- Abgerundete Listenkarten und vereinheitlichte kleine Radien (`86f0925`).

### Entfernt
- Schärfe-Filter-Chips in der Kopfzeile (`736a826`).

### Geändert
- README beschreibt Liste und Direktlinks (`f33480c`).

## [0.4.0] – 2026-12-22

### Hinzugefügt
- Persönliches Intro-Overlay, Share-Vorschau (OG/Twitter) und Favicon (`b0d9d8c`),
  Vorschau mit Aarons Foto (`0717b08`).
- Offline-Bundle: globe.gl 2.46.2 und Natural-Earth-GeoJSON lokal eingebunden
  (`f6acc60`).
- Vorrecherche `PRIOR_ART.md` (`7a635a7`, `3c2e700`).
- Zwei weitere Soßenfotos (Fengwei Luobo, Pul Biber) und aktualisiertes
  Flaschenfoto (`2dbf379`).

### Geändert
- README dokumentiert Offline-Setup und Direktlinks (`7a635a7`).

## [0.3.0] – 2026-12-22

### Hinzugefügt
- Soßenkatalog auf 25 Einträge aus 11 Ländern erweitert, Linter
  `tools/lint_sauces.py` (`ea5e153`).
- 23 Produktfotos in `images/` (`2609b8f`, `ed218a7`).

### Geändert
- `.gitignore` schließt private Entwürfe und Rohfoto aus (`5ecbc2e`).

## [0.2.0] – 2026-12-22

### Hinzugefügt
- Interaktiver 3D-Globus mit Länder-Hervorhebung, Hover-Label und Soßen-Fokus
  (`0545596`).
- Erste Soßendaten in `sauces.json` (`0545596`).

### Geändert
- README beschreibt Globus und Bedienung (`0545596`).

## [0.1.0] – 2026-12-22

### Hinzugefügt
- Statisches Grundgerüst: `index.html` mit Titel „Für Aaron – 30“ und README
  (`863c921`).
