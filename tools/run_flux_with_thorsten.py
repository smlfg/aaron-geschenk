#!/usr/bin/env python3
"""Harmonisiert alle deterministischen Composites mit lokalem FLUX
und lässt Thorsten (pycoach-speak) PARALLEL jede Soße ansagen.

Ablauf pro Bild:
  1. Startet `pycoach-speak` (Thorsten) im Hintergrund (Name, Land, Region, Scoville, Zitat).
  2. Startet gleichzeitig `mflux-generate-flux3-edit` auf dem deterministischen Composite
     aus `.agent-drafts/composites/<slug>.jpg` (+ Studio-Foto als 2. Referenz).
  3. Wartet, bis Bild + Stimme fertig sind, aktualisiert die Live-Galerie
     `.agent-drafts/flux-out/live_gallery.html` (mit Auto-Refresh alle 10 s).

Aufruf:
    python3 tools/run_flux_with_thorsten.py --steps 4 --size 1024 --skip-existing
    python3 tools/run_flux_with_thorsten.py --only irn-sahar-jalapeno,tur-melis-jalapeno --steps 6
"""
from __future__ import annotations

import argparse
import html
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SAUCES_JSON = ROOT / "sauces.json"
COMP_DIR = ROOT / ".agent-drafts" / "composites"
IMAGES_DIR = ROOT / "images"
OUT_DIR = ROOT / ".agent-drafts" / "flux-out"
SPEAK_BIN = Path.home() / ".local" / "bin" / "pycoach-speak"

DONE_BASE = {"chn-fengwei-luobo", "idn-sambal-brandal", "mex-cholula-chipotle"}

PROMPT_TPL = (
    "A photorealistic candid supermarket tasting stand photograph identical to the first image. "
    "Keep Aaron's face, smile, hair, blue sweater, black BioGourmet apron, wooden counter, "
    "tree banner, HÖFER column, and background completely unchanged. "
    "Harmonize only the lighting, reflections, subtle shadows, and edges around Aaron's hand "
    "holding {product}, matching the warm supermarket lighting. "
    "Keep the packaging shape, cap, colors, and every word on the label completely sharp, exact, and legible."
)


def clean_for_tts(text: str) -> str:
    """Entfernt Emojis, chinesische/arabische Sonderzeichen und Klammerzusätze für Thorsten."""
    # Klammern mit fremden Schriften entfernen
    t = re.sub(r"\([^)]*[\u4e00-\u9fff\u0600-\u06ff\uac00-\ud7af]+[^)]*\)", "", text)
    # Übrige CJK/Arabisch/Hangul/Emojis entfernen
    t = re.sub(r"[\u4e00-\u9fff\u0600-\u06ff\uac00-\ud7af\U00010000-\U0010ffff\u2600-\u27bf]+", "", t)
    t = re.sub(r"\s+", " ", t).strip(" –-:,")
    return t


def write_live_gallery(sauces: list[dict], out_dir: Path) -> Path:
    cards = []
    for i, s in enumerate(sauces, 1):
        slug = Path(s["bild"]).stem
        name = html.escape(s["name"])
        land = html.escape(s.get("land", ""))
        region = html.escape(s.get("region", ""))
        flux_jpg = out_dir / f"{slug}.jpg"
        comp_jpg = COMP_DIR / f"{slug}.jpg"
        if flux_jpg.exists():
            badge = '<span class="badge ok">FLUX fertig</span>'
            left_src = f"{slug}.jpg"
        elif slug in DONE_BASE:
            badge = '<span class="badge base">Premium-Basis</span>'
            left_src = f"../../aaron-verkauf/{slug}.jpg"
        else:
            badge = '<span class="badge wait">Composite</span>'
            left_src = f"../composites/{slug}.jpg"
        cards.append(
            f'<figure class="card">'
            f'<img src="{html.escape(left_src)}" alt="{name}">'
            f'<figcaption><strong>{i}. {name}</strong>'
            f'<span>{land} · {region} · {badge}</span></figcaption>'
            f'</figure>'
        )
    page = f"""<!doctype html>
<html lang="de"><head><meta charset="utf-8">
<meta http-equiv="refresh" content="15">
<title>Aaron verkauft – Live FLUX Galerie (25)</title>
<style>
  body {{ font-family: system-ui, sans-serif; background: #10131a; color: #f2f4f8; margin: 24px; }}
  h1 {{ margin: 0 0 6px; }} p {{ color: #9aa3b2; margin: 0 0 18px; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 14px; }}
  .card {{ margin: 0; background: #181c26; border: 1px solid #2b3140; border-radius: 12px; padding: 8px; }}
  .card img {{ width: 100%; aspect-ratio: 1 / 1; object-fit: cover; border-radius: 8px; display: block; }}
  figcaption {{ margin-top: 6px; font-size: 12.5px; display: flex; flex-direction: column; gap: 3px; }}
  figcaption span {{ color: #9aa3b2; font-size: 11.5px; }}
  .badge {{ padding: 1px 6px; border-radius: 999px; font-size: 10.5px; font-weight: 600; }}
  .badge.ok {{ background: #1e4620; color: #b6ff3b; }}
  .badge.base {{ background: #26314a; color: #9ec5ff; }}
  .badge.wait {{ background: #3b2e16; color: #ffd166; }}
</style></head><body>
<h1>Aaron verkauft – Live FLUX Galerie ({len(sauces)} Soßen)</h1>
<p>Aktualisiert sich automatisch alle 15 Sekunden.</p>
<div class="grid">{''.join(cards)}</div>
</body></html>
"""
    p = out_dir / "live_gallery.html"
    p.write_text(page, encoding="utf-8")
    return p


LESSONS: list[tuple[str, str]] = [
    ("Rand-Floodfill", "Warum wir erst klassisch ausschneiden: Ein Rand-Floodfill erkennt nur weißes Studio-Licht, das am Bildrand hängt. Weiße Etiketten im Inneren bleiben dadurch komplett geschützt."),
    ("Anti-Aliasing & Feathering", "Eine harte Ein-Null-Maske erzeugt Treppenstufen an der Kante. Ein ganz leichter Weichzeichner auf dem Alpha-Kanal, etwa 0,8 Pixel, lässt die Flasche sauber in den Hintergrund gleiten."),
    ("Layering & Okklusion", "Damit das Produkt wirklich gehalten aussieht, liegen drei Ebenen übereinander: Hintergrund, neues Produkt, und ganz vorne Aarons Handmaske. Erst die Finger vor dem Etikett verkaufen die Illusion."),
    ("Farbtemperatur anpassen", "Studiofotos sind kühl und grell ausgeleuchtet, der Supermarkt ist warm und leicht dunkler. Schon fünf Prozent weniger Helligkeit und etwas mehr Rotanteil lassen das Glas sofort echter wirken."),
    ("Kontaktschatten", "Das Gehirn prüft als Erstes, ob etwas Schatten wirft. Ein weicher, leicht versetzter dunkler Schatten direkt hinter Produkt und Hand klebt das Objekt physikalisch in die Szene."),
    ("Diffusion & Steps", "Ein Diffusionsmodell fängt bei Rauschen an und entrauscht Schritt für Schritt. Bei acht Steps siehst du schon Struktur und Licht. Bei vier Steps geht es doppelt so schnell, bleibt aber nah am Vorbild."),
    ("Hybrid statt reinem Text-to-Image", "Wenn ein Bildmodell ein Etikett aus dem Nichts malt, rät es Buchstaben. Durch das deterministische Composite als Vorbild muss Flux nur noch Licht und Kanten angleichen."),
    ("Quantisierung auf Apple Silicon", "Das Flag minus q acht presst die Modellgewichte von sechzehn auf acht Bit. Du sparst massiv Arbeitsspeicher auf dem Mac und gewinnst Tempo, bei fast gleicher Bildqualität."),
    ("Seed & Determinismus", "Der Seed ist der Startpunkt des Zufallsrauschens. Gleiches Prompt, gleiches Bild, gleicher Seed bedeutet reproduzierbare Ergebnisse. Perfekt für Vorher-Nachher-Tests."),
    ("Resampling beim Skalieren", "Beim Verkleinern von Studiofotos nutzen wir Lanczos-Resampling, weil es feine Kanten und kleine Schrift scharf hält. Beim Drehen um ein bis zwei Grad sorgt Bicubic für glatte Diagonalen."),
    ("Hautmaske & Farbfallen", "Eine einfache RGB-Hautregel fängt schnell gelbe Etiketten mit ein, weil Gelb auch viel Rot hat. Erst der Ausschluss von starkem Gelb mit niedrigem Blau trennt Hand und Label sauber."),
    ("Warum GenAI bei Schrift stolpert", "Bildmodelle arbeiten im komprimierten Latent Space, nicht mit echten Zeichen-Glyphen. Deshalb werden kleine Buchstaben wie Ezogelin weich oder falsch, während Menschen und Licht super aussehen."),
    ("Latent Space & VAE", "Ein Variational Autoencoder schrumpft ein 1024-Pixel-Bild auf ein viel kleineres Raster aus Zahlen. Dort rechnet Flux billiger, und am Ende baut der Decoder daraus wieder echte Pixel."),
    ("Inpainting vs. Ganzbild", "Beim Ganzbild-Editing kann das Modell leicht Gesicht oder Logo verschieben. Beim gezielten Inpainting schützt eine Maske den Rest, sodass nur Hand und Glasnaht neu gerechnet werden."),
    ("Multi-Image-Conditioning", "Flux Edit nimmt mehrere Referenzbilder gleichzeitig: Bild eins gibt Pose und Komposition vor, Bild zwei liefert das unverfälschte Studio-Detail als Anker für Farben und Form."),
    ("Perspektive & Brennweite", "Eine Produktpackung, die deutlich größer als das Gesicht ist, wirkt sofort wie hineinkopiert. Deshalb richtet sich die Zielgröße immer nach dem alten Objekt in derselben Handebene."),
    ("Spiegelungen & Glas", "Glasflaschen verraten schlechte Montagen sofort, weil echte Supermarkt-Lichter fehlen. Ein kurzes Diffusions-Pass legt genau diese warmen Reflexe natürlich über die Rundung."),
    ("Schärfentiefe & Bokeh", "Der Kühlschrank im Hintergrund ist unscharf, Aarons Hand und Produkt sind scharf. Wenn ein Produkt unnatürlich nachgeschärft wirkt, bricht die Tiefe sofort auf."),
    ("JPEG vs. PNG & Qualität", "PNG speichert verlustfrei als Zwischenstufe für Flux. Fürs Web reicht JPEG bei Qualität 84: deutlich kleinere Datei, aber bei Chroma-Subsampling werden feine rote Ränder manchmal leicht weich."),
    ("Posen-Varianz gegen Monotonie", "Wenn alle 22 Bilder exakt denselben Winkel haben, wirkt die Galerie wie eine Schablone. Schon wechselnde Vorlagen für Glas, Flasche und Tüte plus kleine Drehungen brechen das Muster auf."),
    ("Validation Data & Ground Truth", "Deine drei fertigen Premium-Bilder sind Gold wert: Sie dienen gleichzeitig als visuelle Messlatte für Qualität und als echte Basis-Posen für alle weiteren Produkte."),
    ("Deterministisch + GenAI als Pipeline", "Das große Prinzip dahinter: Alles, was exakt sein muss, wie Text, Logo und Position, löst deterministischer Code. Alles, was organisch wirken muss, wie Licht und Schatten, löst GenAI."),
]


def start_thorsten(text: str) -> subprocess.Popen | None:
    if not SPEAK_BIN.exists():
        print(f"warn: {SPEAK_BIN} fehlt — ohne Sprache weiter", flush=True)
        return None
    proc = subprocess.Popen(
        [str(SPEAK_BIN)],
        stdin=subprocess.PIPE,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        text=True,
    )
    assert proc.stdin is not None
    proc.stdin.write(text)
    proc.stdin.close()
    return proc


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="Komma-getrennte Slugs")
    ap.add_argument("--steps", type=int, default=4)
    ap.add_argument("--size", type=int, default=1024)
    ap.add_argument("--quantize", default="8")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--skip-existing", action="store_true")
    ap.add_argument("--no-voice", action="store_true")
    ap.add_argument("--copy-to-repo", action="store_true",
                    help="Fertige Bilder zusätzlich nach aaron-verkauf/<slug>.jpg kopieren")
    args = ap.parse_args()

    if shutil.which("mflux-generate-flux3-edit") is None:
        raise SystemExit("mflux-generate-flux3-edit fehlt")

    all_sauces = json.loads(SAUCES_JSON.read_text(encoding="utf-8"))
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    write_live_gallery(all_sauces, OUT_DIR)

    if args.only:
        wanted = {s.strip() for s in args.only.split(",") if s.strip()}
        queue = [s for s in all_sauces if Path(s["bild"]).stem in wanted]
    else:
        queue = all_sauces

    total = len(queue)
    for idx, s in enumerate(queue, 1):
        slug = Path(s["bild"]).stem
        name_tts = clean_for_tts(s["name"])
        land_tts = clean_for_tts(s.get("land", ""))
        region_tts = clean_for_tts(s.get("region", ""))
        scov_tts = clean_for_tts(s.get("scoville", ""))
        zitat_tts = clean_for_tts(s.get("zitat", ""))

        if slug in DONE_BASE and not args.only:
            print(f"[{idx}/{total}] skip {slug} (Premium-Basis)", flush=True)
            continue

        dst = OUT_DIR / f"{slug}.jpg"
        if args.skip_existing and dst.exists():
            print(f"[{idx}/{total}] skip {slug} (existiert)", flush=True)
            continue

        comp = COMP_DIR / f"{slug}.jpg"
        prod = IMAGES_DIR / f"{slug}.jpg"
        if not comp.exists():
            print(f"[{idx}/{total}] FEHLT Composite: {comp}", flush=True)
            continue

        lesson_title, lesson_body = LESSONS[(idx - 1) % len(LESSONS)]
        speech = (
            f"Lektion {idx}, {lesson_title}, während Flux Bild {idx} von {total} rechnet. "
            f"{lesson_body}"
        )

        voice_proc = None if args.no_voice else start_thorsten(speech)
        raw_png = OUT_DIR / f".raw-{slug}.png"
        print(f"[{idx}/{total}] flux {slug} ({args.steps} steps, {args.size}px) …", flush=True)

        subprocess.run([
            "mflux-generate-flux3-edit",
            "--model", "flux3-image-klein",
            "-q", args.quantize,
            "--mlx-cache-limit-gb", "8",
            "--image-paths", str(comp), str(prod),
            "--prompt", PROMPT_TPL.format(product=s["name"]),
            "--width", str(args.size),
            "--height", str(args.size),
            "--steps", str(args.steps),
            "--seed", str(args.seed),
            "--output", str(raw_png),
        ], check=True)

        subprocess.run([
            "sips", "-s", "format", "jpeg", "-s", "formatOptions", "84",
            str(raw_png), "--out", str(dst),
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        raw_png.unlink(missing_ok=True)

        if args.copy_to_repo:
            shutil.copy2(dst, ROOT / "aaron-verkauf" / f"{slug}.jpg")

        write_live_gallery(all_sauces, OUT_DIR)
        if voice_proc is not None:
            voice_proc.wait()
        print(f"[{idx}/{total}] ok   {slug} -> {dst.name}", flush=True)

    print(f"fertig! Galerie: {OUT_DIR / 'live_gallery.html'}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
