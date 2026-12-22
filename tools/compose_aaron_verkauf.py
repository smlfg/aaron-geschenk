#!/usr/bin/env python3
"""Deterministischer Produkt-Compositor für „Aaron verkauft sie“-Bilder.

Nimmt die freigestellten Studio-Produktfotos (weißer Hintergrund) aus `images/`,
setzt sie pixelgenau in passende Premium-Vorlagen aus `aaron-verkauf/` ein und
legt Aarons Finger/Hand wieder sauber über den Produkt-Rand.

Das Ergebnis hat 100 % scharfe, unverfälschte Etiketten. Optional kann man
danach `mflux-generate-flux3-edit` mit wenigen Steps zur sanften Licht-/Kanten-
Harmonisierung darüberlaufen lassen.

Aufruf:
    python3 tools/compose_aaron_verkauf.py --out-dir .agent-drafts/composites
    python3 tools/compose_aaron_verkauf.py --only tur-ezogelin-pul-biber --out-dir .agent-drafts/composites
    python3 tools/compose_aaron_verkauf.py --out-dir aaron-verkauf --write-manifest
"""
from __future__ import annotations

import argparse
import html
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter
from scipy import ndimage

ROOT = Path(__file__).resolve().parent.parent
IMAGES_DIR = ROOT / "images"
VALID_DIR = ROOT / "aaron-verkauf"
SAUCES_JSON = ROOT / "sauces.json"

# Bereits durch Premium-Modelle erzeugte Bilder (Validation Data / Basis-Posen).
BASE_DONE = {"chn-fengwei-luobo", "idn-sambal-brandal", "mex-cholula-chipotle"}

# Koordinaten auf den 1381x1400-Vorlagen (gemessen per Raster-Overlay).
TEMPLATES: dict[str, dict] = {
    "jar": {
        "file": VALID_DIR / "idn-sambal-brandal.jpg",
        # Altes Glas: x=468..616, y=545..862
        "box": (468, 545, 616, 862),
        # Fingerspitzen links (überlappen den linken Rand des Glases)
        "hand_box": (420, 650, 496, 845),
        "default_tilt": -1.5,
    },
    "bottle": {
        "file": VALID_DIR / "mex-cholula-chipotle.jpg",
        # Alte Flasche: x=414..528, y=526..930
        "box": (414, 526, 528, 930),
        # Fingerspitzen links
        "hand_box": (358, 675, 434, 880),
        "default_tilt": 1.0,
    },
    "pouch": {
        "file": VALID_DIR / "chn-fengwei-luobo.jpg",
        # Alte Tüte: x=282..618, y=566..1095
        "box": (282, 566, 618, 1095),
        # Hand liegt flach VOR der rechten Seite der Tüte
        "hand_box": (548, 776, 695, 946),
        "default_tilt": -0.8,
    },
}

# Bewusste Zuordnung nach Produktform + leichter Winkel-/Größen-Varianz.
PRODUCT_PLAN: dict[str, dict] = {
    # --- Neue Studio-Fotos (Commit fb596b3) ---
    "tur-ezogelin-pul-biber": {"tpl": "jar", "tilt": -2.0, "scale": 1.08},
    "idn-sambal-diamond": {"tpl": "jar", "tilt": 1.2, "scale": 1.15},
    "irn-sahar-jalapeno": {"tpl": "bottle", "tilt": 2.0, "scale": 1.05},
    "tur-melis-jalapeno": {"tpl": "bottle", "tilt": -2.2, "scale": 1.06},
    "usa-ab-extra-hot": {"tpl": "bottle", "tilt": 1.5, "scale": 1.06},
    "usa-ab-garlic-reaper": {"tpl": "bottle", "tilt": -1.8, "scale": 1.06},
    "usa-ab-jalapeno": {"tpl": "bottle", "tilt": 2.4, "scale": 1.06},
    "usa-ab-rojo-habanero": {"tpl": "bottle", "tilt": -1.2, "scale": 1.06},
    "usa-ab-white": {"tpl": "bottle", "tilt": 1.0, "scale": 1.06},
    # --- Restliche Produkte ---
    "chn-lao-gan-ma-crispy": {"tpl": "jar", "tilt": 1.6, "scale": 1.08},
    "chn-lao-gan-ma-peanuts": {"tpl": "jar", "tilt": -2.4, "scale": 1.08},
    "chn-duo-la-jiao": {"tpl": "jar", "tilt": -1.5, "scale": 1.12},
    "kor-obap-bibimbap": {"tpl": "pouch", "tilt": 1.0, "scale": 0.98},
    "jpn-sb-la-yu": {"tpl": "bottle", "tilt": -2.5, "scale": 1.04},
    "jpn-redcap-small": {"tpl": "bottle", "tilt": 1.8, "scale": 1.03},
    "tha-maepranom": {"tpl": "jar", "tilt": -1.0, "scale": 1.06},
    "mex-cholula-original": {"tpl": "bottle", "tilt": -1.6, "scale": 1.02},
    "mex-cholula-chili-lime": {"tpl": "bottle", "tilt": 2.2, "scale": 1.02},
    "tur-tat-aci-sos": {"tpl": "bottle", "tilt": -2.0, "scale": 1.04},
    "sau-rana-hot-sauce": {"tpl": "bottle", "tilt": 1.4, "scale": 1.05},
    "gbr-encona-exxxtra-hot": {"tpl": "bottle", "tilt": -1.4, "scale": 1.05},
    "tha-zab-mike-suki": {"tpl": "bottle", "tilt": 2.1, "scale": 1.06},
}


def cutout_white_bg(im: Image.Image, threshold: int = 238, soft_band: int = 18) -> Image.Image:
    """Entfernt reinen weißen Studio-Hintergrund via Rand-Floodfill."""
    rgb = im.convert("RGB")
    arr = np.array(rgb, dtype=np.float32)

    # Pixel, die nahe an reinem Weiß liegen
    dist_white = np.sqrt(np.sum((255.0 - arr) ** 2, axis=2))
    is_near_white = dist_white < (255 - threshold) * np.sqrt(3)

    # Nur Flächen, die mit dem Bildrand verbunden sind (weiße Etiketten bleiben erhalten!)
    labeled, _ = ndimage.label(is_near_white)
    border_labels = set()
    border_labels.update(np.unique(labeled[0, :]).tolist())
    border_labels.update(np.unique(labeled[-1, :]).tolist())
    border_labels.update(np.unique(labeled[:, 0]).tolist())
    border_labels.update(np.unique(labeled[:, -1]).tolist())
    border_labels.discard(0)

    bg_mask = np.isin(labeled, list(border_labels))
    # Kleine Ausreißer im Hintergrund schließen, Kante weich auslaufen lassen
    fg_mask = ~bg_mask
    fg_mask = ndimage.binary_fill_holes(fg_mask)
    fg_mask = ndimage.binary_erosion(fg_mask, iterations=1)

    alpha = (fg_mask.astype(np.uint8) * 255)
    alpha_im = Image.fromarray(alpha, mode="L").filter(ImageFilter.GaussianBlur(radius=0.8))

    # Sauberen engen Zuschnitt auf das Produkt berechnen
    bbox = alpha_im.getbbox()
    rgba = rgb.convert("RGBA")
    rgba.putalpha(alpha_im)
    if bbox:
        rgba = rgba.crop(bbox)
    return rgba


def match_supermarket_light(product_rgba: Image.Image) -> Image.Image:
    """Passt Studio-Weißlicht sanft an das warme Supermarkt-Licht an."""
    r, g, b, a = product_rgba.split()
    rgb = Image.merge("RGB", (r, g, b))
    # Ganz leichte Wärme + minimal weniger grelle Studio-Helligkeit
    rgb = ImageEnhance.Brightness(rgb).enhance(0.95)
    rgb = ImageEnhance.Contrast(rgb).enhance(1.03)
    arr = np.array(rgb, dtype=np.float32)
    arr[:, :, 0] = np.clip(arr[:, :, 0] * 1.03, 0, 255)
    arr[:, :, 2] = np.clip(arr[:, :, 2] * 0.96, 0, 255)
    warm = Image.fromarray(arr.astype(np.uint8), mode="RGB")
    r2, g2, b2 = warm.split()
    return Image.merge("RGBA", (r2, g2, b2, a))


def extract_hand_mask(base_rgb: Image.Image, hand_box: tuple[int, int, int, int]) -> Image.Image:
    """Erkennt Hauttöne innerhalb der Hand-Region, damit Finger VOR dem Produkt liegen."""
    x0, y0, x1, y1 = hand_box
    crop = np.array(base_rgb.crop(hand_box), dtype=np.float32)
    r, g, b = crop[:, :, 0], crop[:, :, 1], crop[:, :, 2]
    # Einfache, robuste Hautton-Heuristik für warmes Innenlicht;
    # schließt gelbes Etikett aus (starkes Gelb hat hohes g und sehr niedriges b).
    is_yellow_label = (r > 180) & (g > 150) & (b < 95) & ((g - b) > 75)
    skin = (
        ~is_yellow_label
        & (r > 125)
        & (g > 70)
        & (b > 50)
        & (r > g * 1.06)
        & (r > b * 1.18)
        & ((r - np.minimum(g, b)) > 25)
    )
    skin = ndimage.binary_opening(skin, iterations=1)
    skin = ndimage.binary_closing(skin, iterations=2)
    skin = ndimage.binary_fill_holes(skin)
    mask = Image.fromarray((skin.astype(np.uint8) * 255), mode="L")
    mask = mask.filter(ImageFilter.GaussianBlur(radius=1.2))
    return mask


def compose_one(slug: str, out_dir: Path, tilt_override: float | None = None) -> Path:
    spec = PRODUCT_PLAN[slug]
    tpl = TEMPLATES[spec["tpl"]]
    base = Image.open(tpl["file"]).convert("RGB")
    prod_raw = Image.open(IMAGES_DIR / f"{slug}.jpg")
    prod = match_supermarket_light(cutout_white_bg(prod_raw))

    bx0, by0, bx1, by1 = tpl["box"]
    bw, bh = bx1 - bx0, by1 - by0
    scale_mul = float(spec.get("scale", 1.0))

    # Produkt so skalieren, dass es die alte Produktfläche sauber überdeckt
    pw, ph = prod.size
    fit_scale = max(bw / pw, bh / ph) * scale_mul
    # Extrem breite Produkte leicht begrenzen, damit die Hand nicht erschlagen wird
    max_w = int(bw * 1.38)
    new_w = max(1, round(pw * fit_scale))
    new_h = max(1, round(ph * fit_scale))
    if new_w > max_w:
        factor = max_w / new_w
        new_w = round(new_w * factor)
        new_h = round(new_h * factor)

    prod_resized = prod.resize((new_w, new_h), Image.Resampling.LANCZOS)
    tilt = spec.get("tilt", tpl["default_tilt"]) if tilt_override is None else tilt_override
    if abs(tilt) > 0.05:
        prod_resized = prod_resized.rotate(tilt, resample=Image.Resampling.BICUBIC, expand=True)

    cx = (bx0 + bx1) // 2
    cy = (by0 + by1) // 2
    px = cx - prod_resized.width // 2
    py = cy - prod_resized.height // 2

    canvas = base.convert("RGBA")

    # Sanfter Kontaktschatten direkt hinter dem Produkt
    shadow_alpha = prod_resized.split()[3].filter(ImageFilter.GaussianBlur(radius=8))
    shadow = Image.new("RGBA", prod_resized.size, (18, 12, 8, 0))
    shadow.putalpha(shadow_alpha.point(lambda v: int(v * 0.32)))
    canvas.alpha_composite(shadow, (px - 6, py + 8))

    # Neues Produkt einsetzen
    canvas.alpha_composite(prod_resized, (px, py))

    # Aarons Hand / Finger wieder sauber davor legen
    hx0, hy0, hx1, hy1 = tpl["hand_box"]
    hand_crop = base.crop((hx0, hy0, hx1, hy1)).convert("RGBA")
    hand_mask = extract_hand_mask(base, (hx0, hy0, hx1, hy1))
    hand_crop.putalpha(hand_mask)
    canvas.alpha_composite(hand_crop, (hx0, hy0))

    out_dir.mkdir(parents=True, exist_ok=True)
    dst = out_dir / f"{slug}.jpg"
    canvas.convert("RGB").save(dst, format="JPEG", quality=88, optimize=True)
    return dst


def write_contact_sheet(slugs: list[str], out_dir: Path) -> Path:
    sauces = {Path(s["bild"]).stem: s["name"] for s in json.loads(SAUCES_JSON.read_text())}
    cards = []
    for slug in slugs:
        name = html.escape(sauces.get(slug, slug))
        tpl = PRODUCT_PLAN[slug]["tpl"]
        comp_path = out_dir / f"{slug}.jpg"
        orig_path = IMAGES_DIR / f"{slug}.jpg"
        rel_comp = comp_path.name
        rel_orig = str(orig_path)
        cards.append(
            f'<figure class="card">'
            f'<div class="pair">'
            f'<img src="{html.escape(rel_comp)}" alt="{name} composite">'
            f'<img class="ref" src="file://{html.escape(rel_orig)}" alt="{name} studio">'
            f'</div>'
            f'<figcaption><strong>{name}</strong><span>{slug} · Vorlage: {tpl}</span></figcaption>'
            f'</figure>'
        )
    page = f"""<!doctype html>
<html lang="de"><head><meta charset="utf-8">
<title>Aaron verkauft – Deterministische Composites ({len(slugs)})</title>
<style>
  body {{ font-family: system-ui, sans-serif; background: #10131a; color: #f2f4f8; margin: 24px; }}
  h1 {{ margin: 0 0 8px; }} p {{ color: #9aa3b2; margin: 0 0 20px; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(360px, 1fr)); gap: 16px; }}
  .card {{ margin: 0; background: #181c26; border: 1px solid #2b3140; border-radius: 12px; padding: 10px; }}
  .pair {{ display: grid; grid-template-columns: 2.2fr 1fr; gap: 8px; align-items: center; }}
  .pair img {{ width: 100%; border-radius: 8px; display: block; }}
  .pair img.ref {{ background: #fff; object-fit: contain; max-height: 220px; padding: 6px; box-sizing: border-box; }}
  figcaption {{ display: flex; flex-direction: column; gap: 2px; margin-top: 8px; font-size: 13px; }}
  figcaption span {{ color: #9aa3b2; font-size: 12px; }}
</style></head><body>
<h1>Aaron verkauft – Deterministische Composites ({len(slugs)})</h1>
<p>Links: deterministisches Composite mit 100 % scharfem Originaletikett. Rechts: Studio-Referenz aus <code>images/</code>.</p>
<div class="grid">{''.join(cards)}</div>
</body></html>
"""
    sheet = out_dir / "contact_sheet.html"
    sheet.write_text(page, encoding="utf-8")
    return sheet


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="Komma-getrennte Slugs")
    ap.add_argument("--out-dir", default=".agent-drafts/composites",
                    help="Ausgabeordner (Default: .agent-drafts/composites)")
    ap.add_argument("--write-manifest", action="store_true",
                    help="aaron-verkauf/index.json neu schreiben")
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    if not out_dir.is_absolute():
        out_dir = ROOT / out_dir

    if args.only:
        slugs = [s.strip() for s in args.only.split(",") if s.strip()]
    else:
        slugs = list(PRODUCT_PLAN.keys())

    unknown = [s for s in slugs if s not in PRODUCT_PLAN]
    if unknown:
        raise SystemExit(f"Unbekannte Slugs: {', '.join(unknown)}")

    for slug in slugs:
        dst = compose_one(slug, out_dir)
        print(f"ok  {slug:26s} -> {dst} (tpl={PRODUCT_PLAN[slug]['tpl']})")

    sheet = write_contact_sheet(slugs, out_dir)
    print(f"sheet -> {sheet}")

    if args.write_manifest:
        subprocess.run(
            [sys.executable, str(ROOT / "tools" / "gen_aaron_verkauf_local.py"), "--manifest-only"],
            check=True,
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
