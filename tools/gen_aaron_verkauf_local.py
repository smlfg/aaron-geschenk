#!/usr/bin/env python3
"""Erzeugt „Aaron verkauft sie“-Bilder lokal mit mflux (FLUX 3 Image Klein).

Voraussetzung: `uv tool install --upgrade mflux` (MLX/Metal, Apple Silicon).

Aufruf:
    python3 tools/gen_aaron_verkauf_local.py --only mex-cholula-original
    python3 tools/gen_aaron_verkauf_local.py --all --skip-existing

Output: aaron-verkauf/<produktname>.jpg (oben ~10 % Decke abgeschnitten, max. 1400 px).
Referenzen: aaron-fotos/IMG_20261204_170634177.jpg (Aaron 1),
IMG_20261204_170632720.jpg (Aaron 2), IMG_20261204_170631721.jpg (Stand).
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "aaron-verkauf"
FOTOS = ROOT / "aaron-fotos"
REF_FILES = {
    "aaron1.jpg": "IMG_20261204_170634177.jpg",
    "aaron2.jpg": "IMG_20261204_170632720.jpg",
    "szene.jpg": "IMG_20261204_170631721.jpg",
}
CROP_TOP_FRACTION = 0.105

# Englische Produktbeschreibung je Produktfoto (image/<slug>.jpg).
PRODUCTS = {
    "chn-duo-la-jiao": "a glass jar of Tan Tan Xiang Duo La Jiao chopped red chili peppers with a red label",
    "chn-fengwei-luobo": "a white and red bag of Fishwell Fengwei Luobo seasoned radish snack",
    "chn-lao-gan-ma-crispy": "a glass jar of Lao Gan Ma Crispy Chilli in Oil with a red label and portrait logo",
    "chn-lao-gan-ma-peanuts": "a glass jar of Lao Gan Ma Peanuts in Chilli Oil with a red label and portrait logo",
    "gbr-encona-exxxtra-hot": "a bottle of Encona West Indian Exxxtra Hot Pepper Sauce",
    "idn-sambal-brandal": "a glass jar of Conimex Sambal Brandal with a gold lid and gold label",
    "idn-sambal-diamond": "a bottle of Diamond Sambal Oelek red chili sauce",
    "irn-sahar-jalapeno": "a bottle of Sahar red Jalapeño pepper sauce",
    "jpn-redcap-small": "a small packet of Japanese seven-spice mix (shichimi togarashi)",
    "jpn-sb-la-yu": "a small glass bottle of S&B La-Yu chili oil with an orange cap and yellow label",
    "kor-obap-bibimbap": "a green box of OBAP Korean Bibimbap chili pepper sauce",
    "mex-cholula-chili-lime": "a bottle of Cholula Chili Lime hot sauce with a wooden cap and yellow-green label",
    "mex-cholula-chipotle": "a bottle of Cholula Chipotle hot sauce with a wooden cap and yellow label",
    "mex-cholula-original": "a bottle of Cholula Original hot sauce with a wooden round cap and yellow label",
    "tur-melis-jalapeno": "a bottle of Melis green jalapeño sauce",
    "sau-rana-hot-sauce": "a bottle of Rana Hot Sauce red shatta",
    "tha-maepranom": "a jar of Maepranom Thai Chili Paste (Nam Prik Pao)",
    "tha-zab-mike-suki": "a bottle of Zab Mike Suki Sauce (Nam Jim Suki)",
    "tur-ezogelin-pul-biber": "a clear rectangular spice shaker jar with a green screw cap of Ezogelin Süper Acı Pul Biber crushed red pepper flakes",
    "tur-tat-aci-sos": "a bottle of Tat Acı Sos Turkish hot pepper sauce",
    "usa-ab-extra-hot": "a bottle of Angry Birds Extra Hot hot sauce",
    "usa-ab-garlic-reaper": "a bottle of Angry Birds Garlic Reaper hot sauce",
    "usa-ab-jalapeno": "a bottle of Angry Birds Green Jalapeño hot sauce",
    "usa-ab-rojo-habanero": "a bottle of Angry Birds Rojo Habanero hot pepper sauce",
    "usa-ab-white": "a bottle of Angry Birds Black Bird hot sauce",
}

PROMPT = (
    "A candid vertical smartphone photograph inside a supermarket tasting area. "
    "A friendly man in his early thirties, Aaron, with short slightly messy light-brown hair, "
    "wearing a blue button-up shirt and a black apron, stands behind a light wooden tasting counter. "
    "He smiles at the camera and proudly holds {product} upright toward the viewer in one hand, "
    "exactly as shown in the product reference photo, with the original packaging and every label "
    "unchanged and clearly legible. The setting is the supermarket stand from the reference photo: "
    "wooden slat ceiling with warm lights, a large black column with big white lettering on the right, "
    "a tall banner with a tree illustration behind him, a glass-door refrigerator shelf with jars in "
    "the background, small black slate boards with food samples on skewers and small tasting cups on "
    "the wooden counter. Natural warm supermarket lighting, realistic skin texture, natural hands with "
    "five fingers, shallow depth of field, photorealistic, no other people, no text overlays."
)


def sh(*cmd: str) -> None:
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def prepare_refs(tmp: Path) -> list[Path]:
    refs: list[Path] = []
    for name, src in REF_FILES.items():
        src_path = FOTOS / src
        if not src_path.exists():
            raise SystemExit(f"Referenzfoto fehlt: {src_path}")
        dst = tmp / name
        sh("sips", "-Z", "1200", str(src_path), "--out", str(dst))
        refs.append(dst)
    return refs


def crop_and_save(src: Path, dst: Path) -> None:
    """Obere ~10 % (Decke) abschneiden, volle Breite behalten, auf max. 1400 px skalieren."""
    info = subprocess.run(
        ["sips", "-g", "pixelWidth", "-g", "pixelHeight", str(src)],
        check=True, capture_output=True, text=True,
    ).stdout
    w = int(re.search(r"pixelWidth:\s*(\d+)", info).group(1))
    h = int(re.search(r"pixelHeight:\s*(\d+)", info).group(1))
    top = round(h * CROP_TOP_FRACTION)
    cropped = dst.with_suffix(".tmp.jpg")
    sh("sips", "-c", str(h - top), str(w), "--cropOffset", str(top), "0", str(src), "--out", str(cropped))
    sh("sips", "-Z", "1400", "-s", "format", "jpeg", "-s", "formatOptions", "82", str(cropped), "--out", str(dst))
    cropped.unlink(missing_ok=True)


def write_manifest() -> int:
    """Schreibt aaron-verkauf/index.json mit allen vorhandenen Produktbildern."""
    OUT_DIR.mkdir(exist_ok=True)
    bases = sorted(
        p.stem for p in OUT_DIR.glob("*.jpg")
        if p.stem in PRODUCTS and p.stat().st_size > 0
    )
    (OUT_DIR / "index.json").write_text(
        json.dumps(bases, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"manifest aaron-verkauf/index.json ({len(bases)} Bilder)")
    return len(bases)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="Komma-getrennte Produktnamen (ohne .jpg)")
    ap.add_argument("--all", action="store_true", help="alle Produkte aus PRODUCTS")
    ap.add_argument("--skip-existing", action="store_true")
    ap.add_argument("--manifest-only", action="store_true",
                    help="nur aaron-verkauf/index.json neu schreiben")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--steps", type=int, default=16)
    ap.add_argument("--quantize", default="8")
    ap.add_argument("--width", type=int, default=1152)
    ap.add_argument("--height", type=int, default=1536)
    args = ap.parse_args()

    if args.manifest_only:
        write_manifest()
        return 0

    if args.only:
        slugs = [s.strip() for s in args.only.split(",") if s.strip()]
    elif args.all:
        slugs = list(PRODUCTS)
    else:
        ap.error("--only oder --all angeben")
    unknown = [s for s in slugs if s not in PRODUCTS]
    if unknown:
        raise SystemExit(f"Unbekannte Produkte: {', '.join(unknown)}")

    if shutil.which("mflux-generate-flux3-edit") is None:
        raise SystemExit("mflux fehlt: uv tool install --upgrade mflux")

    OUT_DIR.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="aaron-verkauf-") as td:
        tmp = Path(td)
        refs = prepare_refs(tmp)
        for slug in slugs:
            dst = OUT_DIR / f"{slug}.jpg"
            if args.skip_existing and dst.exists():
                print(f"skip  {slug} (existiert)")
                continue
            product = ROOT / "images" / f"{slug}.jpg"
            if not product.exists():
                print(f"FEHLT {product}")
                continue
            raw = tmp / f"raw-{slug}.png"
            print(f"gen   {slug} …", flush=True)
            subprocess.run([
                "mflux-generate-flux3-edit",
                "--model", "flux3-image-klein",
                "-q", args.quantize,
                "--mlx-cache-limit-gb", "8",
                "--image-paths", *[str(p) for p in refs], str(product),
                "--prompt", PROMPT.format(product=PRODUCTS[slug]),
                "--width", str(args.width), "--height", str(args.height),
                "--steps", str(args.steps), "--seed", str(args.seed),
                "--output", str(raw),
            ], check=True)
            crop_and_save(raw, dst)
            raw.unlink(missing_ok=True)
            write_manifest()
            print(f"ok    {dst.relative_to(ROOT)}")
    write_manifest()
    return 0


if __name__ == "__main__":
    sys.exit(main())
