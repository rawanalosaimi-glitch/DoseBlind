"""Assemble Devpost gallery images (1500x1000 PNG, < 5 MB) with honest captions.

Usage: python scripts/build_gallery.py
"""
import pathlib

from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[1]
M = ROOT / "media"
OUT = M / "gallery"
W, H = 1500, 1000
NAVY = (11, 20, 38)
FONT_B = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
FONT_R = "/usr/share/fonts/opentype/inter/Inter-Regular.otf"


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def framed(src, title, caption, out, light=True):
    img = Image.open(src).convert("RGB")
    canvas = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(canvas)
    d.text((50, 34), title, font=font(FONT_B, 40), fill=(240, 253, 255))
    d.text((50, 90), caption, font=font(FONT_R, 22), fill=(148, 163, 184))
    box_w, box_h = W - 100, H - 190
    r = min(box_w / img.width, box_h / img.height)
    img = img.resize((int(img.width * r), int(img.height * r)), Image.LANCZOS)
    x, y = (W - img.width) // 2, 150 + (box_h - img.height) // 2
    if light:
        d.rounded_rectangle([x - 14, y - 14, x + img.width + 14, y + img.height + 14], 16, fill=(255, 255, 255))
    canvas.paste(img, (x, y))
    canvas.save(out, optimize=True)


def copy(src, out, label=None):
    img = Image.open(src).convert("RGB").resize((W, H), Image.LANCZOS)
    if label:
        d = ImageDraw.Draw(img)
        f = font(FONT_R, 20)
        tw = d.textlength(label, font=f)
        d.rounded_rectangle([W - tw - 46, H - 52, W - 14, H - 14], 10, fill=(11, 20, 38))
        d.text((W - tw - 30, H - 46), label, font=f, fill=(34, 211, 238))
    img.save(out, optimize=True)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for f in OUT.glob("*"):
        f.unlink()
    S = M / "screenshots"
    F = ROOT / "results" / "v3" / "figures"
    shot = "Actual app screenshot"
    items = [
        ("copy", M / "thumbnail" / "doseblind_thumbnail_1500x1000.png", "01_title.png", None),
        ("copy", M / "infographics" / "infographic_problem.png", "02_problem.png", None),
        ("copy", M / "infographics" / "infographic_solution.png", "03_solution.png", None),
        ("copy", S / "05_certificate_map_initial.png", "04_app_blind_spots_single_measurement.png", shot),
        ("copy", S / "04_certificate_map_recommended.png", "05_app_recommended_policy.png", shot),
        ("copy", S / "06_certificate_injected_error.png", "06_app_injected_error_test.png", shot + " · one illustrative plan"),
        ("fig", F / "v3_fig5_example_certificate.png", "07_example_certificate.png",
         ("Blind-Spot Certificate for one synthetic plan",
          "Minimum detectable error per leaf row and bank. Red = blind spot (MDE95 > 1 mm).")),
        ("fig", F / "v3_fig1_tradeoff.png", "08_results_tradeoff.png",
         ("1000 fresh plans: sensitivity vs. extra measurements",
          "Certificate allocation matched 'always two' with 27% fewer extra measurements; not better than the half shift.")),
        ("fig", F / "v3_fig2_calibration.png", "09_results_calibration.png",
         ("Predictions made before measuring were calibrated",
          "ECE 0.006, AUC 0.998 on the pre-registered confirmatory set (synthetic).")),
        ("fig", F / "v3_fig4_robustness.png", "10_results_robustness_negative.png",
         ("Negative result: weaker on error shapes it does not model",
          "Stripe errors: certificate allocation lost sensitivity vs. the half shift (95% CI excludes 0).")),
        ("copy", S / "08_v3_validation.png", "11_app_validation_page.png", shot),
        ("copy", M / "infographics" / "system_architecture.png", "12_architecture.png", None),
    ]
    for kind, src, name, extra in items:
        out = OUT / name
        if kind == "copy":
            copy(src, out, extra)
        else:
            framed(src, extra[0], extra[1], out)
        kb = out.stat().st_size / 1024
        assert kb < 5 * 1024, (name, kb)
        print(f"{name}: {kb:.0f} KB")


if __name__ == "__main__":
    main()
