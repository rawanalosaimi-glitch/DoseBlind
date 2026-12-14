"""Compose the demo MP4 from REAL app screenshots and result figures, with burned-in captions.
Also writes the SRT subtitles, the narration script and the storyboard from the same scene list.

Usage: python scripts/build_video.py     (needs ffmpeg on PATH)
"""
import json
import pathlib
import subprocess
import textwrap

from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[1]
M = ROOT / "media"
SUB = ROOT / "submission"
WORK = ROOT / "media" / "video_frames"
S = json.loads((ROOT / "results" / "summary_metrics.json").read_text())
T = S["test"]["strategies"]
X = S["stress"]["strategies"]
P = S["test"]["paired_ai_vs"]["ai_minus_fixed_half"]
FB = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
FR = "/usr/share/fonts/opentype/inter/Inter-Regular.otf"
W, H = 1920, 1080


def card(title, lines, out):
    img = Image.new("RGB", (1500, 1000), (11, 20, 38))
    d = ImageDraw.Draw(img)
    d.text((90, 110), title, font=ImageFont.truetype(FB, 64), fill=(34, 211, 238))
    y = 250
    for ln in lines:
        for w in textwrap.wrap(ln, 52):
            d.text((90, y), w, font=ImageFont.truetype(FR, 38), fill=(226, 232, 240))
            y += 54
        y += 22
    img.save(out)
    return out


def scenes():
    lim = card("Limitations — what we cannot claim", [
        "• Synthetic 2-D simulation only: no real detectors, phantoms or patients.",
        f"• AI vs. half-spacing shift: {P['sensitivity_difference'][0]:+.3f} sensitivity, NOT statistically significant (p = {P['mcnemar_exact_p']:.2f}).",
        f"• On unseen stripe-shaped errors the fixed half-shift did slightly better ({X['fixed_half']['sensitivity'][0]:.3f} vs {X['ai']['sensitivity'][0]:.3f}).",
        "• Not a medical device. Next step: phantom validation with a real array."], WORK / "card_limitations.png")
    end = card("DoseBlind AI", ["Detect the unseen. Measure with confidence.", "",
                                "Open-source research prototype · Python, scikit-learn, Streamlit, Plotly",
                                "All results: synthetic simulation, reproducible with one command."], WORK / "card_end.png")
    G = M / "gallery"
    SH = M / "screenshots"
    return [
        (8, G / "01_title.png", "Title card (concept graphic)", "",
         "Hi! This is DoseBlind AI. Our question: after a QA measurement, where should the next detector-array measurement go?"),
        (13, G / "02_problem.png", "Problem infographic (concept graphic)", "",
         f"Detector arrays only see dose where detectors are. In our simulation, one measurement caught {T['single']['sensitivity'][0]*100:.0f}% of hidden hot and cold spots; small ones between detectors were often missed."),
        (12, G / "03_solution.png", "Solution infographic (concept graphic)", "",
         "DoseBlind AI estimates where a deviation may still be hidden, then recommends one shift of the whole array for a supplementary measurement."),
        (10, SH / "03_lab_controls.png", "App: Simulation Lab controls", "Set field, spacing, detector size, noise, errors, seed",
         "This is the working app. I choose the field type, detector spacing and size, noise level, and the hidden errors."),
        (12, SH / "04_lab_initial_measurement.png", "App: Generate Scenario → Run Initial Measurement", "Click both buttons",
         "I generate a scenario and run the initial measurement. Each detector reading is compared with the expected value from the plan. One detector is flagged."),
        (14, SH / "06_lab_recommendation.png", "App: Analyze Blind Spots → Run AI Recommendation", "Click both buttons",
         "The trained model builds a risk map using only what a physicist would know: the plan, the geometry and the residuals. It then ranks every possible array shift and recommends one."),
        (12, SH / "07_lab_comparison.png", "App: Perform Supplementary Measurement → Compare Results", "Click both buttons",
         "After the supplementary measurement, we compare strategies. In this illustrative scenario the AI-guided shift found both deviations; the half-spacing shift found one."),
        (10, SH / "08_lab_ground_truth.png", "App: ground-truth toggle", "Toggle 'Show simulation ground truth'",
         "The ground truth is shown only for teaching. It is isolated in the code and never used by the AI — we test this automatically."),
        (9, SH / "10_ai_ranking.png", "App: AI Analysis page", "Open 'AI Analysis'",
         "The AI Analysis page shows the candidate ranking, the input features and an uncertainty status. When evidence is weak, it says so."),
        (15, G / "08_results_sensitivity.png", "Result figure from results/figures", "",
         f"We tested on 600 held-out scenarios with equal budgets. Sensitivity rose from {T['single']['sensitivity'][0]:.2f} with one measurement to {T['fixed_half']['sensitivity'][0]:.2f} with the standard half-spacing shift and {T['ai']['sensitivity'][0]:.3f} with AI guidance."),
        (11, G / "09_results_paired.png", "Paired comparison figure", "",
         "AI clearly beat random shifts, but its advantage over the half-spacing shift was small and not statistically significant."),
        (13, lim, "Limitations card", "",
         "This is a simulation study, not a medical device. On a new error shape, the simple half-shift did slightly better, so real phantom validation is the next step."),
        (9, end, "End card", "",
         "DoseBlind AI: detect the unseen, measure with confidence. Thank you!"),
    ]


def frame(src, caption, out):
    canvas = Image.new("RGB", (W, H), (7, 13, 26))
    img = Image.open(src).convert("RGB")
    r = 880 / img.height
    img = img.resize((int(img.width * r), 880), Image.LANCZOS)
    canvas.paste(img, ((W - img.width) // 2, 14))
    d = ImageDraw.Draw(canvas)
    f = ImageFont.truetype(FR, 34)
    lines = textwrap.wrap(caption, 92)
    y = 910 + (150 - 46 * len(lines)) // 2
    for ln in lines:
        tw = d.textlength(ln, font=f)
        d.text(((W - tw) / 2, y), ln, font=f, fill=(240, 253, 255))
        y += 46
    canvas.save(out)


def ts(t):
    return f"{int(t//3600):02d}:{int(t%3600//60):02d}:{int(t%60):02d},{int(round((t-int(t))*1000)):03d}"


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    sc = scenes()
    lst, srt, t = [], [], 0.0
    script = ["# Demo Video Script — DoseBlind AI", "",
              f"Total length: {sum(s[0] for s in sc)} s. Simple English narration; read at a calm pace. "
              "The MP4 (`submission/DoseBlind_AI_Demo.mp4`) is composed from **real app screenshots** and **real result figures**, "
              "with these lines burned in as captions (no voice track). You may record your own voice over it.", "",
              "| # | Time | Visual (file) | Required app interaction | On-screen text / caption = narration |", "|---|---|---|---|---|"]
    story = ["# Demo Storyboard — DoseBlind AI", "", "Each scene uses an actual file in this repository.", ""]
    for i, (dur, src, visual, action, text) in enumerate(sc):
        fp = WORK / f"f{i:02d}.png"
        frame(src, text, fp)
        lst.append(f"file '{fp.name}'\nduration {dur}")
        srt.append(f"{i+1}\n{ts(t)} --> {ts(t+dur)}\n{text}\n")
        rel = pathlib.Path(src).relative_to(ROOT)
        script.append(f"| {i+1} | {ts(t)[3:8]}–{ts(t+dur)[3:8]} | {visual} (`{rel}`) | {action or '–'} | {text} |")
        story.append(f"## Scene {i+1} ({ts(t)[3:8]}–{ts(t+dur)[3:8]}) — {visual}\n* **Show:** `{rel}`\n"
                     f"* **Do in app:** {action or 'nothing (static graphic)'}\n* **Narration / caption:** {text}\n")
        t += dur
    lst.append(f"file 'f{len(sc)-1:02d}.png'")
    (WORK / "list.txt").write_text("\n".join(lst) + "\n")
    SUB.mkdir(exist_ok=True)
    (SUB / "DoseBlind_AI_Demo_subtitles.srt").write_text("\n".join(srt))
    script += ["", "## Live-demo variant", "If presenting live: `streamlit run app/streamlit_app.py`, open Simulation Lab, set "
               "field type `multi_region`, spacing 10 mm, seed 3 (other controls default), then press the buttons in order: "
               "Generate Scenario → Run Initial Measurement → Analyze Blind Spots → Run AI Recommendation → Perform Supplementary "
               "Measurement → Compare Results. Say clearly that this scenario was chosen to illustrate the workflow and is not representative."]
    (SUB / "Demo_Video_Script.md").write_text("\n".join(script) + "\n")
    (SUB / "Demo_Storyboard.md").write_text("\n".join(story))
    out = SUB / "DoseBlind_AI_Demo.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(WORK / "list.txt"),
                    "-f", "lavfi", "-t", str(t), "-i", "anullsrc=channel_layout=stereo:sample_rate=44100",
                    "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "22",
                    "-c:a", "aac", "-shortest", "-movflags", "+faststart", str(out)], check=True)
    print("video", out, f"{t:.0f}s", f"{out.stat().st_size/1e6:.1f} MB")


if __name__ == "__main__":
    main()
