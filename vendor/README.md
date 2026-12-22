# Vendor-Dateien (lokal gebündelt)

Diese Dateien werden **lokal** von `index.html` geladen. Zur Laufzeit gibt es keine
externen Requests mehr (kein CDN, kein GitHub, keine Schriftarten).

| Datei | Version / Stand | Quelle | Lizenz | SHA-256 |
| --- | --- | --- | --- | --- |
| `globe.gl.min.js` | `globe.gl@2.46.2` | https://unpkg.com/globe.gl@2.46.2/dist/globe.gl.min.js | MIT | `2c3e445c04d121215910a89688b96091c8a72071c122a4f830081a39b636c94c` |
| `ne_110m_admin_0_countries.geojson` | Commit `6820a9c794bd` (2026-08-22) | https://github.com/vasturiano/globe.gl/blob/6820a9c794bd/example/datasets/ne_110m_admin_0_countries.geojson | Natural Earth: Public Domain | `a4d67eac9c75d5b6f20170d2b07bb53ea791536b0c8e5ebae3ba94df093f76e0` |

## Aktualisieren

1. Neue `globe.gl`-Version von npm/unpkg herunterladen (Datei ersetzen).
2. GeoJSON von einem festen Commit (nicht `master`) des globe.gl-Repos laden.
3. `shasum -a 256 vendor/*` prüfen und diese Tabelle aktualisieren.
4. Seite einmal komplett im Browser laden und Hover/Klick auf ein Land testen.
