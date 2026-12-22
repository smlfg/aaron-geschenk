# Für Aaron – 30

Interaktiver 3D-Globus mit scharfen Soßen – eine statische Webseite für Aaron zum 30. Geburtstag.

## Inhalt
- `index.html` – deutschsprachige Seite mit Titel „Für Aaron – 30“ und interaktivem 3D-Globus.
- `sauces.json` – alle Soßendaten als Array von Objekten.

## Technik
- **Globus:** [globe.gl](https://globe.gl/) von vasturiano, per CDN von unpkg
  (`https://unpkg.com/globe.gl@2.46.2/dist/globe.gl.min.js`).
- **Länderdaten:** öffentliches Natural-Earth-World-GeoJSON
  (`ne_110m_admin_0_countries.geojson`), geladen per URL. Die Länder werden über die
  Property `ISO_A3` (mit Fallback auf `ISO_A3_EH` / `ISO_A2`) zugeordnet.
- **Hervorhebung:** Länder mit Soßen werden orange eingefärbt, beim Hover gelb.
  Ein Hover-Label zeigt Land und Anzahl der Soßen.
- **Panel:** Klick auf ein Land öffnet ein Panel (Desktop: seitlich, ab 900 px) bzw. ein
  Bottom-Sheet (Mobil) mit Name, Scoville, Herstellung und Verwendung aller Soßen
  des Landes. Das Panel ist schließbar (Button oder ESC).
- **Mobil:** Touch-fähig, Globus füllt den Bildschirm, Bottom-Sheet scrollt.
- **Auto-Rotation:** Der Globus dreht sich automatisch; beim Ziehen mit dem Finger
  pausiert die Rotation und läuft danach weiter.
- Nur statische Dateien, keine Build-Schritte, kein Server nötig.

## Datenformat `sauces.json`
Array von Objekten:

    {
      "iso": "MEX",            // ISO_A3 des Landes
      "land": "Mexiko",
      "name": "Chipotle",
      "scoville": "1.000–2.000 SHU",
      "herstellung": "…",
      "verwendung": "…",
      "bild": null            // optional: Pfad oder URL eines Bildes
    }

Es sind 3 Einträge als **PLATZHALTER** markiert (je einer für MEX, USA und THA) –
diese erscheinen im Panel mit gestricheltem Rahmen und gelber Beschriftung und
können einfach durch echte Soßen ersetzt werden. Ein Land wird hervorgehoben,
sobald es mindestens einen Eintrag mit passendem `iso` hat.

## Lokal ansehen
Öffne `index.html` im Browser oder starte einen kleinen Server:

    python3 -m http.server 8000

Dann http://localhost:8000 aufrufen.

## Anpassen
Soßen in `sauces.json` ergänzen oder ändern. Das Styling steckt im eingebetteten
`<style>`-Block in `index.html`.
