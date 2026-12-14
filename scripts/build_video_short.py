"""Compose the SHORT (< 2 min) narrated demo MP4 from REAL app screenshots and result figures.

Narration: synthetic English voice generated locally with Piper TTS (https://github.com/rhasspy/piper, MIT) using the
"en-us-libritts-high" voice (trained on LibriTTS, CC BY 4.0). Captions are burned in, and an SRT file, a narration
script and a storyboard are written from the same scene list. All numbers are read from results/v3/headline.json
(pre-registered V3 confirmatory set).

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
HL = json.loads((ROOT / "results" / "v3" / "headline.json").read_text())
SN = HL["sens"]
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
    P, S1, S3 = HL["primary"], HL["S1"], HL["S3"]
    meth = card("How we tested (fairly)", [
        "• Thresholds chosen on 300 development plans, then frozen.",
        "• Protocol and file hashes committed to git BEFORE the test data existed.",
        f"• {HL['n_plans']} fresh synthetic plans, {HL['n_relevant']} physical errors, tested once.",
        "• Baselines: standard half-spacing shift, always two shifts, a pitch rule, the V2 ML model."], WORK / "card_methods.png")
    end = card("Honest conclusion", [
        f"• Predictions calibrated (ECE {S3['ece']:.3f}); {S1['saved_pct']:.0f}% fewer extra measurements than always-two.",
        f"• Not better than the standard half shift (primary endpoint not met).",
        "• Weaker on error shapes outside its library. Synthetic simulation only; not a medical device.",
        "", "DoseBlind: Detect the unseen. Measure with confidence."], WORK / "card_end.png")
    G = M / "gallery"
    single, sl = SN["single"][0], HL["single_leaf"]["single"]
    return [
        (G / "01_title.png",
         "DoseBlind: which delivery errors can your QA measurement not see?",
         "This is DoseBlind. Before a radiotherapy plan is checked, it answers one question: which delivery errors can "
         "this Q A measurement not see?"),
        (G / "02_problem.png",
         f"Detectors sit 5 to 10 mm apart; leaves are 5 mm wide. One measurement caught {single*100:.0f}% of simulated errors, "
         f"{sl*100:.0f}% of single-leaf errors.",
         f"Detector arrays sample dose every five to ten millimetres, but a leaf is only five millimetres wide. In our "
         f"simulation, one measurement caught {single*100:.0f} percent of physical errors, and only {sl*100:.0f} percent of "
         "single leaf errors. A pass does not say what was missed."),
        (G / "03_solution.png",
         "From the plan and detector geometry alone, it simulates every plausible leaf and jaw error and its detection probability.",
         "DoseBlind uses only the plan and the detector description. It simulates every plausible leaf and jaw error, "
         "applies detector averaging and noise, and computes the probability that each error would be flagged."),
        (G / "04_app_blind_spots_single_measurement.png",
         "The result is a Blind-Spot Certificate: the smallest detectable error at each leaf row. Red rows are blind spots.",
         "The result is a blind spot certificate. For each leaf row it gives the smallest error the measurement can "
         "reliably detect. Red rows are blind spots."),
        (G / "05_app_recommended_policy.png",
         "It then recommends zero, one or two shifted extra measurements, only where they are needed.",
         "It then recommends zero, one or two shifted extra measurements, only where they are needed."),
        (G / "06_app_injected_error_test.png",
         "Test it: a 1 mm leaf error in the weakest row is missed by the standard shift and caught by two shifts.",
         "You can test it. Here a one millimetre leaf error in the weakest row is missed by the standard shift, and "
         "caught by the two shift pattern, as the certificate predicted."),
        (meth,
         "Thresholds frozen on development data; protocol committed before 1000 fresh plans were generated and tested once.",
         "We froze all thresholds on development data, committed the protocol before the test data existed, and tested "
         "once on one thousand fresh plans."),
        (G / "09_results_calibration.png",
         f"Predictions made before measuring were calibrated: ECE {S3['ece']:.3f}, AUC {S3['auc']:.3f}.",
         "The predictions, made before any measurement, matched what really happened."),
        (G / "08_results_tradeoff.png",
         f"Same sensitivity as always taking two extra measurements, with {S1['saved_pct']:.0f}% fewer. Not better than the standard half shift.",
         f"Used to allocate measurements, it matched always taking two extra measurements, with {S1['saved_pct']:.0f} "
         "percent fewer. But it was not better than the standard half shift, so our primary endpoint was not met."),
        (G / "10_results_robustness_negative.png",
         "Negative result: on error shapes outside its library, certificate-based choices lost sensitivity.",
         "And on error shapes outside its library, it did worse. We report that too."),
        (end,
         "Synthetic simulation only. Not a medical device. Detect the unseen. Measure with confidence.",
         "This is a simulation study, not a medical device. DoseBlind. Detect the unseen. Measure with confidence."),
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
    script = ["# Demo Video Script — DoseBlind V3 (narrated)", "",
              "The MP4 (`submission/DoseBlind_V3_Demo.mp4`) is composed from **real app screenshots** and **real "
              "result figures**, with burned-in captions and a **synthetic English narration** (Piper TTS, LibriTTS voice, "
              "CC BY 4.0). You may replace the narration with your own voice by reading the 'Narration' column.", "",
              "| # | Time | Visual (file) | Caption | Narration (spoken) |", "|---|---|---|---|---|"]
    story = ["# Demo Storyboard — DoseBlind V3 (narrated)", "", "Each scene uses an actual file in this repository.", ""]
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
    (SUB / "DoseBlind_V3_Demo_subtitles.srt").write_text("\n".join(srt))
    script += ["", f"Total length: {t:.0f} s."]
    (SUB / "Demo_Video_Script.md").write_text("\n".join(script) + "\n")
    (SUB / "Demo_Storyboard.md").write_text("\n".join(story))
    out = SUB / "DoseBlind_V3_Demo.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(WORK / "vlist.txt"),
                    "-f", "concat", "-safe", "0", "-i", str(WORK / "alist.txt"),
                    "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "22",
                    "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-ac", "2", "-shortest", "-movflags", "+faststart", str(out)], check=True)
    print("video", out, f"{t:.1f}s", f"{out.stat().st_size/1e6:.1f} MB")
    assert t < 120, "video must stay under 2 minutes"


if __name__ == "__main__":
    main()
