# Prior Art

Stand: 2026-12-22. Ersetzt den Ein-Block-Stand von 2026-08-22 durch vier getrennte Bereiche: Tech-Stack, UX/UI, Rezepte & Quellen pro Sauce, Restlücken.

## 1. Tech-Stack

Problem: Eine persönliche Geburtstagsseite soll 23–25 Soßen aus 11 Ländern als frei drehbare 3D-Welt auf Desktop und Handy ohne Server/Build zeigen.
Searched: internal ✓ (Repo, `vendor/README.md` m. Hashes, `index.html` 45 KB inline) · official ✓ (globe.gl-/Natural-Earth-Doku) · external ✓ ("globe.gl vs three-globe vs cesium static site GeoJSON", "world-atlas TopoJSON countries-110m", "single-file PWA GitHub Pages no build")
Candidates:
- globe.gl 2.46.2 (MIT, lokal `vendor/globe.gl.min.js`, 1,84 MB) — https://github.com/vasturiano/globe.gl — deckt Choropleth-Polygone, Hover/Klick, Labels, `pointOfView`+OrbitControls ab Werk; fehlt: Touch-Klick zuverlässig (eigener Tap-Check im Code), Autorestart-Logik.
- three-globe (MIT) — https://github.com/vasturiano/three-globe — dieselbe Engine eine Ebene tiefer, volle Kontrolle über Szene/Licht; fehlt: fertige DOM-/Panel-Integration, mehr eigener Glue-Code für denselben Effekt.
- CesiumJS (statisch, ohne Build z. B. Wiki Globe) — https://github.com/cwtf/wiki-globe · Überblick https://www.intelligentgraphicandcode.com/development/threejs-interfaces/geospatial — deckt Tiles/3D-Tiles/echte Geodaten-Plattform; fehlt: Leichtgewicht für ein Geschenk (große Plattform, Kanonen auf Spatzen).
- Länderdaten: Natural Earth 110m GeoJSON lokal (476 KB, gepinnter Commit+SHA in `vendor/README.md`) vs. world-atlas-TopoJSON 110m (~105 KB) — https://github.com/topojson/world-atlas — TopoJSON spart ~75 % Größe, braucht aber Konvertierung (Client oder einmalig offline); beide 110m lassen Kleinststaaten weg (165/193 UN-Staaten, 50m hätte alle 193).
- Hosting/Offline: GitHub Pages statisch (aktuell) vs. Single-File-PWA (Manifest+Service-Worker) — https://stackandsolder.com/posts/single-file-pwa-github-pages.html — PWA deckt Installierbarkeit+Offline-Cache ab; fehlt: Cache-Versionierung ohne neue Fehlerquelle (stale Versionen auf Aarons Handy).
Decision: REUSE (globe.gl + gepinntes GeoJSON + GitHub Pages + kein Build bleiben; TopoJSON/PWA nur bei Größen-/Offline-Bedarf)
Saved: eigener 3D-Renderer, Geodaten-Pipeline, Framework/Build-Kette, Backend/Login
Residual risk: externe Assets sind gebündelt, aber Updates bleiben manuell (Hash-Tabelle pflegen, danach Klick/Hover im Browser testen).

## 2. UX/UI

Problem: Einmaliges Geschenk-Erlebnis auf dem Handy: Enthüllung, drehbare Welt, Soße je Land finden und lesen – ohne Anleitung, ohne Account.
Searched: internal ✓ (`index.html`: Intro-Overlay m. Fokusfalle, Schärfe-Chips, Vollbild-Sheet mobil / Seitenpanel ≥900 px, Swipe+Pfeiltasten, `#MEX`-Hash) · official ✓ (Material-3-Bottom-Sheet-A11y, MDN `prefers-reduced-motion`) · external ✓ ("3D globe gift website wrap as gift", "map UI mobile list alternative bottom sheet accessibility")
Candidates:
- Geschenk-Welten: „Nuestro mundo“ (Wrap-as-Gift+Hülle öffnen) — https://martinasoles.com/work/nuestro-mundo.html · Bondlyfe (ein Link, kein App/Account) — https://bondlyfe.com/worlds — decken Enthüllungs-Moment und Verschenk-Link ab; fehlt: Soßen-/Datenmodell, kommerziell/geschlossen bzw. Portfolio-Stück.
- Bondlyfe-Fallback (wichtigster UX-Befund): „If a device can't render 3D, the same world opens as a quiet scrolling page“ — https://bondlyfe.com/worlds — deckt Geräte ohne WebGL ab; fehlt bei uns: keine Listen-/Scroll-Alternative zur 3D-Karte.
- Map-UX-Regeln: immer Listen-Alternative zur Karte, Pin-Labels, Buttons statt nur Gesten, Reduced-Motion respektieren — https://www.floow.design/blog/map-screen-design · Material 3 (Fokus ins Sheet, ESC, 48-dp-Handle, Nicht-Drag-Alternative) — https://m3.material.io/components/bottom-sheets/accessibility — deckt A11y-Muster ab, die wir nur teilweise erfüllen (Fokusfalle nur im Intro, Auto-Rotation läuft trotz Reduced-Motion, keine Land-Navigation per Tastatur, Rückseiten-Länder ohne Signale).
Decision: ADAPT (bestehendes Intro/Sheet/Chips behalten; nur Muster übernehmen: Listen-Alternative + Reduced-Motion für Rotation + Fokus ins Sheet)
Saved: kein neues UI-Framework, kein Design-System, keine Geste muss neu erfunden werden
Residual risk: kleine Länder (KOR, GBR) und Länder auf der Rückseite sind per Drehen schwer zu treffen – ohne Liste bleibt das der Haupt-Reibungspunkt.

## 3. Rezepte & Quellen pro Sauce

Problem: Zu jeder Soße sollen Verwendung/gericht und Herkunft belegt sein – heute sind `herstellung`/`verwendung` Freitext ohne Rezept und ohne Quellenangabe.
Searched: internal ✓ (`sauces.json`: 7 Felder, kein `rezept`/`quelle`-Feld; 25 Einträge, 2 ohne Bild) · official ✓ (TheMealDB-API-Doku, Hersteller-Seiten als Primärquelle) · external ✓ ("hot sauce database Scoville recipes per sauce pairing", "TheMealDB filter by area ingredient", "Cillino sauces matched to food")
Candidates:
- TheMealDB-API (Test-Key `1`, kostenlos, ~300 Gerichte) — https://www.themealdb.com/api.php · Doku https://www.themealdb.com/documentation — deckt Rezepte per Küche (`filter.php?a=`) und Einzel-Zutat ab; fehlt: soßenspezifisches Pairing (nur generisch „hot sauce“), keine offene Lizenz, Live-Abruf bricht „keine externen Requests/offline“ aus `README.md`.
- Schärfe-Datensätze: 214-Soßen-CSV (Name/Produzent/SHU) — https://gist.github.com/mmhuntsberry/c3bc6068a81e230aae37e58787469a5c · SauceSource (React/Express/Postgres) — https://github.com/scheiber/saucesource — decken SHU+Bilder/Bewertungen ab; fehlt: Rezept/Verwendung je Soße, SauceSource wäre Backend-Overkill für 25 Einträge.
- Pairing-Daten: Cillino (456 Soßen nach Gericht: Wings/Tacos/…) — https://cillino.com/ · Restaurant-Lab (377 Hot-Sauce-Gerichte, Pairing-Statistik) — https://flavonomics.com/restaurant-lab/ingredients/hot-sauce — decken „welches Gericht passt“ als Muster ab; fehlt: Rezept je konkreter Soße, beide kuratiert/kommerzielle Daten.
Decision: ADAPT (kein API-Live-Abruf; je Soße ein kuratiertes Gericht + Quellen-URL als neue Felder `rezept`/`quelle` in `sauces.json`, per Linter prüfen; MealDB ggf. nur zur Autoren-Recherche)
Saved: kein Rezept-API-Key, keine Laufzeit-Abhängigkeit, Offline-Eigenschaft bleibt, keine 300-Gerichte-DB bündeln
Residual risk: Ausschreiben von 25 Rezepten+Quellen ist Handarbeit; Hersteller-SHUs widersprechen sich teils (heute schon als Spanne „ca.“ gelöst).

## 4. Was sonst noch fehlt

Problem: Gegenüber Prior Art (Geschenk-Welten, Map-UX, Pairing/Tasting) hat die Seite Lücken, die keine Bibliothek schließt – nur Entscheidung + kleine Ergänzung.
Searched: internal ✓ (Feature-Check `index.html`/`sauces.json`/`README.md`) · external ✓ aus 1–3 plus Tasting-Prior-Art
Candidates/Gaps (nach Priorität):
- Listen-/Such-Ansicht aller 25 Soßen als Alternative zum Globus (Bondlyfe-Fallback + Map-UX-Regel, s. Abschnitt 2) — fehlt komplett; Länder auf Rückseite/kleine Tap-Flächen sind sonst nur durch Drehen findbar.
- Deeplink pro Soße statt nur pro Land (`#MEX` existiert; USA hat 5, CHN/MEX je 4 Soßen) + Teilen pro Soße; fehlt: Soßen-Index im Hash.
- Tasting-/Probier-Element passend zum Geschenk, Muster: Tasting-Party-Kit mit Scorecards — https://hottimesauces.com/pages/tasting-party-kit — fehlt: Abhaken/Bewerten („probiert am …“); rein statisch + optional lokal im Browser speicherbar, kein Account.
- Bild-Lücken + Rechte: 2/25 ohne Bild (`Fengwei Luobo`, `Ezogelin Pul Biber`), `images/` ohne Lizenz-/Quellen-README — fehlt: Herkunftsnachweis je Foto (wie bei `vendor/` schon vorbildlich).
- Persönlicher Auftakt-Text: `INTRO.text` in `index.html` ist absichtlich leer (dokumentiert in `README.md`) — fehlt: Samuels Text vor Verschenken eintragen, sonst bleibt der Moment generisch.
- Kleinigkeiten: PWA-Manifest/Service-Worker optional (s. Abschnitt 1; nur wenn Aaron sie offline/installiert nutzen soll), 50m-GeoJSON nur falls je ein Kleinststaat dazukommt, UI-Test über `tools/lint_sauces.py` hinaus ist heute keiner.
Decision: BUILD LAST, aber klein (Liste/Suche + `rezept`/`quelle` + Soßen-Hash zuerst; Tasting-Checkliste danach; PWA nur auf Zuruf)
Saved: kein neues Framework/Backend nötig – alles mit dem vorhandenen Vanille-JS + `sauces.json` machbar
Residual risk: Jede Ergänzung muss die 340-px-/Touch-Tests im Kopf behalten; sonst wird die Geschenk-Seite zur App mit Pflege.

## 5. Animationen

Problem: Die Seite soll sich beim Antippen und Wechseln lebendig anfühlen (Geschenk-Moment), ohne Bibliothek, ohne Ruckeln auf dem Handy und ohne Reduced-Motion zu verletzen.
Searched: internal ✓ (Animationen heute: Intro-Fade/Scale, Sheet-Slide 320 ms, Kameraflug 800 ms, Auto-Rotation, Hover-Label, Spinner; Liste/Toggle/Bildwechsel sind hart) · official ✓ (globe.gl Arcs/Rings/pointOfView, MDN View Transitions, Chrome Modern Web Guidance Motion) · external ✓ ("globe.gl animation rings arcs", "View Transitions API static site", "celebration confetti micro-interactions reduced motion")
Candidates:
- globe.gl Rings/Arcs (offiziell, bereits gebündelt) — https://github.com/vasturiano/globe.gl/tree/master/example/emit-arcs-on-click — deckt Ripple-Ring beim Antippen eines Landes + kurze Leuchtspur; fehlt: nichts, nur `ringsData`/`ringColor` (bei Reduced Motion aus). Pause-Knopf für Auto-Rotation fehlt dagegen (WCAG 2.2.2, Chrome Guidance Motion).
- View Transitions API (same-document, Baseline 2025; cross-document seit Dez. 2026) — https://developer.chrome.com/docs/web-platform/view-transitions · https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/At-rules/@view-transition — deckt Morph vom Listen-Mini-Bild ins Sheet-Foto mit `view-transition-name` und Fade beim Soßenwechsel; fehlt in älteren Browsern (Fallback = harter Schnitt, progressiv).
- CSS-Micro-Interactions ohne Lib (Chrome Modern Web Guidance Motion) — https://developer.chrome.com/docs/modern-web-guidance/guides/ui-behaviors/motion — deckt Button-Press (100 ms), Toggle-Slide (150 ms), Listen-Stagger, KI-Bild-Crossfade, `prefers-reduced-motion` pro Effekt; fehlt: nichts, kein GSAP/Lottie/confetti-Paket nötig.
- Celebration/Confetti nur als Canvas, 40–80 Partikel, 0,8–1,5 s, statischer Ersatz bei Reduced Motion — https://www.exodeui.com/learn/celebration-confetti-animation/ · Gift-Unboxing-Referenz https://github.com/natnaelengeda/v0-gift-unboxing-animation — deckt einen einzigen „Moment“ (z. B. erster „Aaron verkauft sie“-Tap); fehlt: Zurückhaltung, nicht bei jedem Klick.
Decision: ADAPT (Vanilla-CSS/JS + globe.gl-Rings + optional View Transitions; keine Animations-Bibliothek, keine Sound-Autoplay)
Saved: ~100 KB+ GSAP/Lottie/Canvas-Confetti-Lib, Build-Schritt, zusätzliche Requests
Residual risk: Jede neue Bewegung braucht einen Reduced-Motion-Zweig und einen Mobile-Test (390 px, keine Frame-Drops, Auto-Rotation pausierbar).
