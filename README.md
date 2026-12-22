# Für Aaron – 30

Interaktiver 3D-Globus mit scharfen Soßen – eine statische Webseite für Aaron zum 30. Geburtstag.

## Inhalt
- `index.html` – deutschsprachige Seite mit Titel „Für Aaron – 30“ und interaktivem 3D-Globus.
- `sauces.json` – alle Soßendaten als Array von Objekten.
- `images/` – Produktfotos der Soßen (`bild`-Pfad in `sauces.json`).

## Technik
- **Globus:** [globe.gl](https://globe.gl/) von vasturiano, lokal gebündelt
  (`vendor/globe.gl.min.js`, Version 2.46.2, MIT).
- **Länderdaten:** öffentliches Natural-Earth-World-GeoJSON
  (`vendor/ne_110m_admin_0_countries.geojson`), lokal gebündelt, festgehalten über
  einen Commit des globe.gl-Repos. Die Länder werden über die
  Property `ISO_A3` (mit Fallback auf `ISO_A3_EH` / `ISO_A2`) zugeordnet.
  Herkunft, Hashes und Update-Weg: `vendor/README.md`.
- **Keine externen Requests:** Die Seite lädt zur Laufzeit nur eigene Dateien
  (HTML, CSS, JS, JSON, Bilder). Sie funktioniert damit auch ohne CDN/Zugang zu
  GitHub; für das lokale Öffnen braucht der Browser wegen `fetch()` einen kleinen
  HTTP-Server (siehe unten).
- **Link-Vorschau:** `og-image.png` (1200×630) plus Open-Graph-/Twitter-Tags und
  `favicon.svg` für Teilen per WhatsApp & Co.
- **Auftakt:** Persönliches Intro-Overlay beim Öffnen („Welt entdecken“).
  Titel, Button und der persönliche Text stehen oben im Script von `index.html`
  im Block `INTRO`. `INTRO.text` ist absichtlich noch leer – dort kommt Samuels
  persönlicher Text hinein (mehrzeilig erlaubt); solange er leer ist, wird kein
  Textabsatz angezeigt. ESC/Enter schließen den Auftakt, Auto-Rotation pausiert
  so lange.
- **Schärfe-Filter:** Chips „Alle · Mild · Mittel · Scharf“ in der Kopfzeile filtern
  die hervorgehobenen Länder und die Soßen im Fokus. Einordnung über die obere
  SHU-Grenze: Mild bis 5.000, Mittel bis 30.000, Scharf darüber.
- **Hervorhebung:** Länder mit Soßen werden orange eingefärbt, beim Hover gelb.
  Ein Hover-Label zeigt Land und Anzahl der Soßen.
- **Soßen-Fokus (Handy zuerst):** Klick auf ein Land öffnet die Soße im Fokus –
  oben **Bild** und **Info** (Land, Schärfe, Herstellung) nebeneinander, darunter
  **Verwendung & Zweck**. Gibt es mehrere Soßen im Land, schaltet man oben per
  Chips oder Wischen zwischen ihnen um. Der Globus dreht sich zum gewählten Land.
  Auf dem Handy ist der Fokus eine Vollbild-Ansicht mit Zurück-Pfeil, auf Desktop
  ein Panel an der Seite. Direktlink auf ein Land: `index.html#MEX`.
- **Mobil:** Touch-fähig, Inhalt scrollt im Fokus, Wischen wechselt zwischen Soßen
  desselben Landes.
- **Auto-Rotation:** Der Globus dreht sich automatisch; beim Ziehen mit dem Finger
  pausiert die Rotation und läuft danach weiter.
- Nur statische Dateien, keine Build-Schritte; Hosting oder ein einfacher Statik-Server genügt.

## Datenformat `sauces.json`
Array von Objekten:

    {
      "iso": "MEX",            // ISO_A3 des Landes
      "land": "Mexiko",
      "name": "Chipotle",
      "scoville": "ca. 1.000–2.000 SHU",
      "herstellung": "…",
      "verwendung": "…",
      "bild": null            // optional: Pfad oder URL eines Bildes
    }

Die Datei enthält 25 Einträge aus 11 Ländern (23 Soßen, 1 Snack, 1 Gewürzflocken) – keine Platzhalter. Ein Land wird
hervorgehoben, sobald es mindestens einen Eintrag mit passendem `iso` hat.

`index.html` stellt Einträge, die das Wort „platzhalter“ im Namen oder in der Herstellung
enthalten, weiterhin gestrichelt mit gelber Beschriftung dar, falls später wieder
Platzhalter ergänzt werden.

## Prüfen
Vor Änderungen an `sauces.json` den Linter ausführen:

    python3 tools/lint_sauces.py

Er prüft Struktur, Schlüsselreihenfolge, ISO-Codes, Scoville-Format, verbotene
Meta-/Platzhalterwörter und englische Wortreste. Exit 0 bei 0 Fehlern.

## Lokal ansehen
Chrome & Co. blockieren `fetch()` bei `file://`; deshalb einen kleinen Server starten:

    python3 -m http.server 8000

Dann http://localhost:8000 aufrufen. Die Seite braucht danach keine Internetverbindung
mehr und lädt keine externen Assets.

Veröffentlicht ist die Seite unter https://smlfg.github.io/aaron-geschenk/.
Die Open-Graph-Bild-URL (`og:image`) in `index.html` zeigt fest auf diese Adresse –
bei einem Domain-Wechsel müssen `canonical`, `og:url`, `og:image` und `twitter:image`
angepasst werden.

## Anpassen
Soßen in `sauces.json` ergänzen oder ändern. Das Styling steckt im eingebetteten
`<style>`-Block in `index.html`.
