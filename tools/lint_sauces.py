#!/usr/bin/env python3
"""Lint für sauces.json – prüft Struktur, Hygiene und Gäste-Tauglichkeit.

Aufruf:  python3 tools/lint_sauces.py
Exit 0 = keine Fehler (Warnungen erlaubt), Exit 1 = mindestens ein Fehler.
Nur Standardbibliothek, keine Abhängigkeiten.
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TARGET = ROOT / "sauces.json"

KEYS = [
    "iso",
    "land",
    "name",
    "scoville",
    "herstellung",
    "verwendung",
    "bild",
    "region",
    "lat",
    "lng",
    "zitat",
]
REQUIRED_STR_KEYS = ("iso", "land", "name", "scoville", "herstellung", "verwendung", "region", "zitat")

# Interne/Meta-Formulierungen, die nie auf einer Gästeseite stehen dürfen.
FORBIDDEN = [
    "platzhalter",
    "unbekannt",
    "nicht sicher",
    "nicht lesbar",
    "sorte unklar",
    "marke nicht",
    "evtl",
    "schätzung",
    "chunk",
    "siehe foto",
    "laut foto",
    "laut etikett",
    "laut chat",
]

# Typische englische Wortfetzen aus billigen Modellen.
ENGLISH_LEAKS = ["eggs", "pasta", "chicken", "beef", "rice", "sauce is", "taste"]

SHU_RE = re.compile(r"^(?:ca\. )?\d{1,3}(?:\.\d{3})*(?:–\d{1,3}(?:\.\d{3})*)? SHU$")
ISO_RE = re.compile(r"^[A-Z]{3}$")
DOUBLE_SPACE_RE = re.compile(r"  +")


def lint(path: Path) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return [f"{path} fehlt"], []
    except json.JSONDecodeError as exc:
        return [f"kein gültiges JSON: {exc}"], []

    if not isinstance(data, list) or not data:
        return ["sauces.json muss ein nicht-leeres JSON-Array sein"], []

    seen_names: set[str] = set()
    seen_pairs: set[tuple[str, str]] = set()

    for i, entry in enumerate(data, 1):
        where = f"Eintrag {i}"
        if not isinstance(entry, dict):
            errors.append(f"{where}: kein Objekt")
            continue
        name = entry.get("name", "?")
        where = f"Eintrag {i} ({name})"

        # Schlüssel exakt und in Reihenfolge
        if list(entry.keys()) != KEYS:
            errors.append(f"{where}: Schlüssel {list(entry.keys())} != {KEYS}")

        # Pflichtfelder nicht leer
        for key in REQUIRED_STR_KEYS:
            val = entry.get(key)
            if not isinstance(val, str) or not val.strip():
                errors.append(f"{where}: '{key}' fehlt oder ist leer")
        lat = entry.get("lat")
        if isinstance(lat, bool) or not isinstance(lat, (int, float)) or not (-90 <= lat <= 90):
            errors.append(f"{where}: 'lat' ({lat!r}) muss eine Zahl zwischen -90 und 90 sein")
        lng = entry.get("lng")
        if isinstance(lng, bool) or not isinstance(lng, (int, float)) or not (-180 <= lng <= 180):
            errors.append(f"{where}: 'lng' ({lng!r}) muss eine Zahl zwischen -180 und 180 sein")
        bild = entry.get("bild")
        if bild is not None and (not isinstance(bild, str) or not bild.strip()):
            errors.append(f"{where}: 'bild' muss null oder ein Pfad/URL sein")

        # ISO-Code
        iso = str(entry.get("iso", ""))
        if not ISO_RE.match(iso):
            errors.append(f"{where}: iso '{iso}' ist kein ISO3-Code")

        # Duplikate
        key_name = str(name).casefold().strip()
        if key_name in seen_names:
            errors.append(f"{where}: doppelter Name")
        seen_names.add(key_name)
        pair = (iso, key_name)
        if pair in seen_pairs:
            errors.append(f"{where}: doppeltes Paar (iso, name)")
        seen_pairs.add(pair)

        # Verbotene Meta-Sprache
        joined = json.dumps(entry, ensure_ascii=False).lower()
        for word in FORBIDDEN:
            if word in joined:
                errors.append(f"{where}: Meta-/Platzhalterwort '{word}'")

        # Typografie
        for key in ("name", "scoville", "herstellung", "verwendung"):
            val = entry.get(key)
            if not isinstance(val, str):
                continue
            if val != val.strip():
                errors.append(f"{where}: '{key}' hat führenden/nachlaufenden Leerraum")
            if DOUBLE_SPACE_RE.search(val):
                errors.append(f"{where}: '{key}' enthält doppelte Leerzeichen")
            if "  " in val:
                errors.append(f"{where}: '{key}' enthält doppelten Leerraum")

        # Scoville-Format
        scov = entry.get("scoville", "")
        if isinstance(scov, str) and scov and not SHU_RE.match(scov):
            errors.append(f"{where}: scoville '{scov}' passt nicht zu 'ca. 1.000–2.000 SHU'")

        # Gäste-Tauglichkeit des Namens
        if isinstance(name, str):
            if len(name) > 70:
                errors.append(f"{where}: Name länger als 70 Zeichen ({len(name)})")
            if "(" in name and any(w in name.lower() for w in ("clarify", "unklar", "evtl", "nicht")):
                errors.append(f"{where}: Klammer im Namen wirkt wie interne Notiz")

        # Sätze: Groß beginnen, Punkt am Ende
        for key in ("herstellung", "verwendung"):
            val = entry.get(key)
            if isinstance(val, str) and val.strip():
                if not val.strip()[0].isupper():
                    errors.append(f"{where}: '{key}' beginnt nicht groß")
                if not val.strip().endswith("."):
                    errors.append(f"{where}: '{key}' endet nicht mit Punkt")
                low = val.lower()
                for leak in ENGLISH_LEAKS:
                    if re.search(rf"\b{re.escape(leak)}\b", low):
                        warnings.append(f"{where}: '{key}' enthält englisches Wort '{leak}'")

    return errors, warnings


def main() -> int:
    errors, warnings = lint(TARGET)
    for msg in errors:
        print(f"ERROR   {msg}")
    for msg in warnings:
        print(f"WARN    {msg}")
    if errors:
        print(f"\n{len(errors)} Fehler, {len(warnings)} Warnungen")
        return 1
    print(f"OK: {len(json.loads(TARGET.read_text(encoding='utf-8')))} Einträge, 0 Fehler, {len(warnings)} Warnungen")
    return 0


if __name__ == "__main__":
    sys.exit(main())
