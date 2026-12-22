# Für Aaron – 30

Digitales Info- und Kochbuch zu Aarons 25 echten scharfen Soßen aus 11 Ländern – als interaktiver 3D-Globus zum 30. Geburtstag.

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
- **Auftakt:** Persönliches Intro-Overlay beim Öffnen („Supi dupi – los geht’s“).
  Titel, Button und der persönliche Text stehen oben im Script von `index.html`
  im Block `INTRO`. `INTRO.text` enthält aktuell den persönlichen Text (Text 1,
  ca. 140 Wörter, mehrzeilig) und wird im Auftakt angezeigt; darunter steht ein
  kleiner Insider-Stempel („Schnapsschildkröte · Pferde-Pause“). ESC/Enter
  schließen den Auftakt, Auto-Rotation pausiert so lange.
- **Persönliche Färbung:** Der Kopfzeilen-Untertitel nennt die Zahlen („25 Soßen ·
  11 Länder · 0 % Alkohol · brennt doppelt“), die Listen-Überschrift lautet „Liste
  für Aaron“. Dazu kommen ein psychedelischer Farbverlauf für Titel, Buttons und
  Akzente sowie dezente Farbglows im Hintergrund. Die Seite ist öffentlich – die
  Begriffe sind Insider-Andeutungen, keine Anleitung.
- **Hervorhebung:** Länder mit Soßen werden orange eingefärbt, beim Hover gelb.
  Ein Hover-Label zeigt Land und Anzahl der Soßen.
- **Soßen-Fokus (Handy zuerst):** Klick auf ein Land oder einen Einzel-Pin öffnet die Soße im Fokus –
  oben **Bild** und **Info** (Ort, Herstellung), darunter **Verwendung & Zweck**,
  eine **Schärfe & Dosierung**-Kachel (logarithmische Skala von Mild bis Brutal,
  Dosierempfehlung und SHU-Erklärung) sowie dezent darunter ein **Aaron-Zitat**.
  Gibt es mehrere Soßen im Land, schaltet man oben per Chips oder Wischen zwischen
  ihnen um. Der Globus dreht sich zum gewählten Land/Pin.
  Auf dem Handy ist der Fokus eine Vollbild-Ansicht mit Zurück-Pfeil, auf Desktop
  ein Panel an der Seite. Direktlinks: siehe Abschnitt „Direktlinks“ unten.
- **Mobil:** Touch-fähig, Inhalt scrollt im Fokus, Wischen wechselt zwischen Soßen
  desselben Landes. Unter 480 px stehen Bild und Info untereinander, alle
  Tapziele sind mindestens 44 px hoch.
- **Liste:** Der Button „Liste“ in der Kopfzeile öffnet eine einfache Liste
  aller Soßen mit Mini-Produktfoto, Name, Land und Scoville als Alternative
  zum Globus – bei 25 Einträgen ohne Suche. Die Auswahl einer Soße fokussiert das
  Land auf dem Globus und öffnet die Soße im Fokus; ESC schließt die Liste wieder.
- **Reduced Motion:** Bei `prefers-reduced-motion: reduce` startet die
  Auto-Rotation nicht, die Kamera fährt ohne Animation zum Land, und die
  Übergänge von Intro, Soßen-Fokus und Hover-Label sind abgeschaltet.
- **Auto-Rotation:** Der Globus dreht sich automatisch; beim Ziehen mit dem Finger
  pausiert die Rotation und läuft danach weiter.
- Nur statische Dateien, keine Build-Schritte; Hosting oder ein einfacher Statik-Server genügt.

## Direktlinks

Die Seite kann über einen Hash in der URL direkt eine Soße öffnen. Beim
Wechseln zwischen Soßen wird der Hash automatisch auf den Slug der aktuellen
Soße aktualisiert, beim Schließen des Fokus wird er entfernt. Ein unbekannter
Hash wird ignoriert. Auflösungsreihenfolge: exakter Slug, eindeutiger
Token-Alias, `#<ISO3>`, `#<ISO3>-<n>`.

- `index.html#MEX` – erstes Element eines Landes (Auftakt wird wie bisher gezeigt).
- `index.html#MEX-2` – zweites Element des Landes in `sauces.json`-Reihenfolge
  (1-basiert; hier „Cholula Chipotle Hot Sauce“).
- `index.html#cholula-chipotle-hot-sauce` – Slug aus dem Soßennamen
  (Kleinbuchstaben, Umlaute/Diakritika entfernt, ß → ss, alles außer
  `[a-z0-9]` wird zu `-`). Bei Namensgleichheit nach dieser Umwandlung wird
  ein Suffix `-2`, `-3`, … angehängt.
- `index.html#chipotle` – Token-Alias: Gehört ein Wort aus einem Slug genau
  einer Soße, öffnet `#<token>` diese Soße (hier eindeutig „Cholula Chipotle
  Hot Sauce“). Mehrdeutige Tokens (z. B. `hot`, `sauce`, `jalapeno`) bekommen
  keinen Alias.

Soßen-Hashes (`#<slug>`, `#<token>`, `#MEX-2`) überspringen den Auftakt und
zeigen die Soße direkt; der reine Land-Hash (`#MEX`) behält das bisherige
Verhalten inkl. Auftakt.

## Datenformat `sauces.json`
Array von Objekten:

    {
      "iso": "MEX",            // ISO_A3 des Landes
      "land": "Mexiko",
      "name": "Chipotle",
      "scoville": "ca. 1.000–2.000 SHU",
      "herstellung": "…",
      "verwendung": "…",
      "bild": null,           // optional: Pfad oder URL eines Bildes
      "region": "Mexiko-Stadt",
      "lat": 18.9,            // Pin-Breitengrad (-90..90)
      "lng": -98.2,           // Pin-Längengrad (-180..180)
      "zitat": "…"            // kurzes Aaron-Zitat aus dem Chat
    }

Die Datei enthält 25 Einträge aus 11 Ländern (23 Soßen, 1 Snack, 1 Gewürzflocken) – keine Platzhalter. Ein Land wird
hervorgehoben, sobald es mindestens einen Eintrag mit passendem `iso` hat.

`index.html` stellt Einträge, die das Wort „platzhalter“ im Namen oder in der Herstellung
enthalten, weiterhin gestrichelt mit gelber Beschriftung dar, falls später wieder
Platzhalter ergänzt werden.

## Aaron verkauft die Soßen (KI-Bilder)

In `aaron-verkauf/` liegen KI-generierte Bilder / Composites für alle **25/25** Soßen,
auf denen Aaron am Höfer-Verkostungsstand steht und die jeweilige Soße präsentiert.
Im Soßen-Fokus startet die Ansicht standardmäßig mit dem **Aaron-Bild** (mit kleinem
Hinweis „KI-Bild“); ein Klick/Tap auf den Button **„Produktfoto“** schaltet mit sanftem
Crossfade auf das Studio-Produktfoto aus `images/` um (und zurück auf „Aaron verkauft sie“).

- Dateiname = Name des Produktfotos, z. B. `images/mex-cholula-chipotle.jpg` →
  `aaron-verkauf/mex-cholula-chipotle.jpg`.
- Der Generator `tools/gen_aaron_verkauf_local.py` schreibt nach jedem Bild
  automatisch `aaron-verkauf/index.json` (Liste der vorhandenen Produktnamen);
  die Seite liest das Manifest beim Start. Neue Bilder also einfach erzeugen
  oder in `aaron-verkauf/` ablegen und
  `python3 tools/gen_aaron_verkauf_local.py --manifest-only` laufen lassen.
- In der „Liste“ tragen Soßen mit KI-Bild ein kleines Badge **„Aaron“**; auf
  Handy/Tablet wird das hochkante KI-Bild ungeschnitten (`contain`) und der
  Umschalter 44 px hoch dargestellt.
- Erzeugt lokal mit `mflux` (FLUX.3 Image Klein, `mflux-generate-flux3-edit`,
  1152×1536) über die Referenzen aus `aaron-fotos/` (2 Aaron-Fotos + Stand) und
  dem jeweiligen Produktfoto; das Script schneidet danach oben ~10 % ab und
  skaliert auf max. 1400 px. Voraussetzung: `uv tool install --upgrade mflux`.
  Prompt im Script: Rollen klar zuweisen („image 1/2 = Aaron, image 3 = Stand,
  image 4 = Produkt“), volles Szenen-Caption statt kurzer Edit-Anweisung.
- Die Bilder sind bewusst als KI-Bild gekennzeichnet (erfundenes Schürzenlogo,
  winzige Etikett-Texte teils ungenau).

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

## Versionen
Die Meilensteine sind als Git-Tags `v0.1.0` bis `v0.6.0` markiert und in
[CHANGELOG.md](CHANGELOG.md) aufgeführt (`git tag -n`).
