"""Compose the SHORT (< 2 min) narrated demo MP4 from REAL app screenshots and result figures.

Narration: synthetic English voice generated locally with Piper TTS (https://github.com/rhasspy/piper, MIT) using the
"en-us-libritts-high" voice (trained on LibriTTS, CC BY 4.0). Captions are burned in, and an SRT file, a narration
script and a storyboard are written from the same scene list. All numbers are read from results/summary_metrics.json
(pre-registered confirmatory set).

Usage: PIPER_MODEL=/path/en-us-libritts-high.onnx python scripts/build_video_short.py   (needs ffmpeg and piper-tts)
"""
import json
import os
import pathlib
import subprocess
import sys
import textwrap
import wave

from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[1]
M = ROOT / "media"
SUB = ROOT / "submission"
WORK = ROOT / "media" / "video_frames_short"
S = json.loads((ROOT / "results" / "summary_metrics.json").read_text())
C, CS = S["confirm"]["strategies"], S["confirm_stress"]["strategies"]
PC = S["confirm"]["paired_ai_vs"]
CA = S["confirm"]["ai_status_analysis"]
FB = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
FR = "/usr/share/fonts/opentype/inter/Inter-Regular.otf"
W, H = 1920, 1080
SPEAKER = 20          # LibriTTS speaker index
PAD = 0.7             # silence after each narration line (s)


def say(x, nd=3):
    """Number -> words for the TTS voice, e.g. 0.906 -> 'zero point nine zero six'."""
    names = "zero one two three four five six seven eight nine".split()
    s = f"{x:.{nd}f}"
    a, b = s.split(".")
    return f"{names[int(a)] if len(a) == 1 else a} point " + " ".join(names[int(c)] for c in b)


def card(title, lines, out):
    img = Image.new("RGB", (1500, 1000), (11, 20, 38))
    d = ImageDraw.Draw(img)
    d.text((90, 110), title, font=ImageFont.truetype(FB, 60), fill=(34, 211, 238))
    y = 250
    for ln in lines:
        for w in textwrap.wrap(ln, 54):
            d.text((90, y), w, font=ImageFont.truetype(FR, 38), fill=(226, 232, 240))
            y += 54
        y += 22
    img.save(out)
    return out


def scenes():
    d = PC["ai_minus_fixed_half"]["sensitivity_difference"]
    meth = card("How we tested (fairly)", [
        "• Same budget for every strategy: ONE extra measurement.",
        "• Our first test set was re-used while fixing a failed first version → not independent.",
        "• So: model frozen, protocol committed to git, then 600 + 200 NEW scenarios tested once.",
        "• Scenario-level statistics (deviations in one scenario share one shift)."], WORK / "card_methods.png")
    end = card("Honest conclusion", [
        f"• AI vs standard half-spacing shift: {d[0]:+.3f} (95% CI {d[1]:+.3f} to {d[2]:+.3f}) → not better.",
        "• Synthetic 2-D simulation only. Not a medical device.",
        "• Value: an open, reproducible test bed and an honest null result.",
        "", "DoseBlind AI — Detect the unseen. Measure with confidence."], WORK / "card_end.png")
    G, SH = M / "gallery", M / "screenshots"
    single, half, ai = C["single"]["sensitivity"][0], C["fixed_half"]["sensitivity"][0], C["ai"]["sensitivity"][0]
    return [
        # (visual, caption, spoken text)
        (G / "01_title.png",
         "DoseBlind AI: after a radiotherapy QA measurement, can AI choose where the next detector-array measurement goes?",
         "This is DoseBlind AI. We asked one question. After a radiotherapy Q A measurement, can A I choose where the next "
         "detector array measurement should go?"),
        (G / "02_problem.png",
         f"Detectors see dose only where they are. One measurement caught {single*100:.0f}% of hidden hot and cold spots.",
         f"Detector arrays only see dose where the detectors are. In our simulation, a single measurement caught "
         f"{single*100:.0f} percent of the hidden hot and cold spots."),
        (SH / "06_lab_recommendation.png",
         "A trained model maps where a missed deviation may hide, using only plan, geometry and residuals, and ranks every array shift.",
         "After the first measurement, a trained model estimates where a missed deviation may still hide. It uses only the "
         "plan, the geometry and the residuals, and then ranks every possible shift of the array."),
        (SH / "07_lab_comparison.png",
         "Then one supplementary measurement is taken and strategies are compared with exactly the same budget.",
         "Then one supplementary measurement is taken, and all strategies are compared with exactly the same budget."),
        (meth,
         "Our first test set was not independent, so we froze the model, pre-registered a protocol and tested once on new data.",
         "Our first test set had been reused while we fixed a failed first version, so it was not independent. We froze the "
         "model, committed a written protocol, and tested once on six hundred new scenarios."),
        (G / "08_results_sensitivity.png",
         f"Any second measurement helped ({single:.2f} → ~{half:.2f}). AI {ai:.3f} vs half-spacing shift {half:.3f}: not better.",
         f"Any second measurement helped. Sensitivity rose from {say(single, 2)} to about {say(half, 2)}. But the A I was not "
         f"better than the standard half spacing shift: {say(ai)} versus {say(half)}."),
        (G / "10_ai_inconclusive.png",
         f"The AI was inconclusive in {CA['n_inconclusive']} of {CA['n_scenarios']} scenarios: honest, but rarely actionable.",
         f"The A I was inconclusive in {CA['n_inconclusive']} of {CA['n_scenarios']} scenarios. It says so honestly, but it "
         "rarely has useful evidence."),
        (G / "09_results_paired.png",
         "An earlier advantage over random shifts did not replicate on independent data.",
         "An earlier advantage over random shifts did not replicate on the independent data. We report both results."),
        (end,
         "Simulation only, not a medical device. The standard shift is hard to beat. Detect the unseen. Measure with confidence.",
         "This is a simulation study, not a medical device. Our honest conclusion: the simple standard shift is hard to beat. "
         "DoseBlind A I. Detect the unseen. Measure with confidence."),
    ]


def frame(src, caption, out):
    canvas = Image.new("RGB", (W, H), (7, 13, 26))
    img = Image.open(src).convert("RGB")
    r = min(880 / img.height, 1860 / img.width)
    img = img.resize((int(img.width * r), int(img.height * r)), Image.LANCZOS)
    canvas.paste(img, ((W - img.width) // 2, 14 + (880 - img.height) // 2))
    d = ImageDraw.Draw(canvas)
    f = ImageFont.truetype(FR, 34)
    lines = textwrap.wrap(caption, 92)
    y = 910 + (150 - 46 * len(lines)) // 2
    for ln in lines:
        tw = d.textlength(ln, font=f)
        d.text(((W - tw) / 2, y), ln, font=f, fill=(240, 253, 255))
        y += 46
    canvas.save(out)


def tts(text, out, model):
    subprocess.run([sys.executable, "-m", "piper", "-m", model, "-c", model + ".json", "-f", str(out), "-s", str(SPEAKER)],
                   input=text.encode(), check=True, capture_output=True)
    with wave.open(str(out)) as w:
        return w.getnframes() / w.getframerate()


def ts(t):
    return f"{int(t//3600):02d}:{int(t%3600//60):02d}:{int(t%60):02d},{int(round((t-int(t))*1000)):03d}"


def main():
    model = os.environ.get("PIPER_MODEL")
    if not model or not os.path.exists(model):
        sys.exit("Set PIPER_MODEL to the path of en-us-libritts-high.onnx (Piper voice, CC BY 4.0 data).")
    WORK.mkdir(parents=True, exist_ok=True)
    sc = scenes()
    vlist, alist, srt, t = [], [], [], 0.0
    script = ["# Demo Video Script — DoseBlind AI (short, narrated)", "",
              "The MP4 (`submission/DoseBlind_AI_Demo_Short.mp4`) is composed from **real app screenshots** and **real "
              "result figures**, with burned-in captions and a **synthetic English narration** (Piper TTS, LibriTTS voice, "
              "CC BY 4.0). You may replace the narration with your own voice by reading the 'Narration' column.", "",
              "| # | Time | Visual (file) | Caption | Narration (spoken) |", "|---|---|---|---|---|"]
    story = ["# Demo Storyboard — DoseBlind AI (short, narrated)", "", "Each scene uses an actual file in this repository.", ""]
    for i, (src, cap, spoken) in enumerate(sc):
        wav = WORK / f"a{i:02d}.wav"
        dur = tts(spoken, wav, model) + PAD
        fp = WORK / f"f{i:02d}.png"
        frame(src, cap, fp)
        vlist.append(f"file '{fp.name}'\nduration {dur:.3f}")
        alist.append(f"file '{wav.name}'")
        srt.append(f"{i+1}\n{ts(t)} --> {ts(t+dur)}\n{spoken.replace('A I', 'AI').replace('Q A', 'QA')}\n")
        rel = pathlib.Path(src).relative_to(ROOT)
        script.append(f"| {i+1} | {ts(t)[3:8]}–{ts(t+dur)[3:8]} | `{rel}` | {cap} | {spoken.replace('A I', 'AI').replace('Q A', 'QA')} |")
        story.append(f"## Scene {i+1} ({ts(t)[3:8]}–{ts(t+dur)[3:8]})\n* **Show:** `{rel}`\n* **Caption:** {cap}\n"
                     f"* **Narration:** {spoken.replace('A I', 'AI').replace('Q A', 'QA')}\n")
        t += dur
    vlist.append(f"file 'f{len(sc)-1:02d}.png'")
    (WORK / "vlist.txt").write_text("\n".join(vlist) + "\n")
    # audio: each clip padded with PAD seconds of silence, then concatenated
    padded = []
    for i in range(len(sc)):
        pw = WORK / f"p{i:02d}.wav"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(WORK / f"a{i:02d}.wav"), "-af",
                        f"apad=pad_dur={PAD}", "-ar", "22050", "-ac", "1", str(pw)], check=True)
        padded.append(f"file '{pw.name}'")
    (WORK / "alist.txt").write_text("\n".join(padded) + "\n")
    (SUB / "DoseBlind_AI_Demo_Short_subtitles.srt").write_text("\n".join(srt))
    script += ["", f"Total length: {t:.0f} s."]
    (SUB / "Demo_Video_Script.md").write_text("\n".join(script) + "\n")
    (SUB / "Demo_Storyboard.md").write_text("\n".join(story))
    out = SUB / "DoseBlind_AI_Demo_Short.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(WORK / "vlist.txt"),
                    "-f", "concat", "-safe", "0", "-i", str(WORK / "alist.txt"),
                    "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "22",
                    "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-ac", "2", "-shortest", "-movflags", "+faststart", str(out)], check=True)
    print("video", out, f"{t:.1f}s", f"{out.stat().st_size/1e6:.1f} MB")
    assert t < 120, "video must stay under 2 minutes"


if __name__ == "__main__":
    main()
