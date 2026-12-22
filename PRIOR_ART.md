# Prior Art

## Prior Art
Problem: Eine persönliche Geburtstagsseite soll 23 echte Soßen aus 11 Ländern als frei drehbare, scharfe 3D-Welt auf Desktop und Handy ohne Server/Build zeigen.
Searched: internal ✓ (Repo, Skills, ~/Projects, Kontext-Wiki) · official ✓ (globe.gl-API/Beispiele, Natural Earth) · external ✓ ("interactive hot sauce map globe github", "globe.gl htmlElementsData labelsData ringsData", "3D globe birthday gift website")
Candidates:
- globe.gl 2.46.2 (MIT) — https://github.com/vasturiano/globe.gl — deckt Polygone, Hover/Klick, Labels, Ringe, HTML-Marker, pointOfView und OrbitControls; fehlt: gebündelte Offline-Daten und Autorestart ab Werk.
- Zelebration / Gift a World / Where We Were — https://zelebration.online/ · https://giftaworld.com/ · https://developers.tripo3d.com/en/showcase/where-we-were — decken persönliche Enthüllung, geführte Orte und Stimme/Fotos; kommerziell/geschlossen bzw. Showcase, kein Hot-Sauce-Datenmodell.
- Hot-Sauce-Karten (Heat Hot Sauce Shop / Canadian Hot Sauce Map / CapsaMark) — https://heathotsauce.com/pages/map · https://hotsaucecanada.ca/canadian-hot-sauce-map/ · https://capsamark.com/ — decken Datenbestand, Schärfe-Filter und Quellen; 2D-Verzeichnisse, kein Geschenk-Erlebnis.
Decision: REUSE (globe.gl bleibt; UX-Muster nur als dünne Integration, kein neuer Stack/Framework)
Saved: eigener 3D-Renderer, Geodaten-Pipeline, Hot-Sauce-Datenbank, Login/Backend
Residual risk: externe Assets (CDN + GitHub-master-GeoJSON) sind unpinned/online; einmal offline bündeln und mit einem echten Browserlauf prüfen.
