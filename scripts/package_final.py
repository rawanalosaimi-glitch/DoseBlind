"""Assemble ../DoseBlind_AI_V3_FINAL_SUBMISSION_READY: Devpost ZIP, START_HERE.pdf (Arabic), Arabic PDFs, complete project ZIP,
git bundle and git-history file.

Usage:
  CHROME_PATH=/opt/pw-browsers/chromium python scripts/package_final.py --docs   # 1) regenerate Arabic PDFs (commit them)
  CHROME_PATH=/opt/pw-browsers/chromium python scripts/package_final.py          # 2) assemble the final folder
"""
import html as H
import os
import pathlib
import shutil
import subprocess
import sys
import zipfile

import markdown
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parents[1]
FINAL = ROOT.parent / "DoseBlind_AI_V3_FINAL_SUBMISSION_READY"
SUB = ROOT / "submission"
EXCL_DIRS = {".venv", "__pycache__", ".pytest_cache", "video_frames", "video_frames_short", ".git"}


def zipdir(out, items, base, skip_ext=(), extra=()):
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for src, arc in extra:
            z.write(src, pathlib.Path("DoseBlind-AI") / arc)
        for it in items:
            p = base / it
            files = [p] if p.is_file() else [f for f in p.rglob("*") if f.is_file()]
            for f in files:
                if set(f.relative_to(base).parts) & EXCL_DIRS or f.suffix in skip_ext or f.name.endswith(".zip"):
                    continue
                z.write(f, pathlib.Path("DoseBlind-AI") / f.relative_to(base))
    return out.stat().st_size / 1e6


def pdf(pw, html_text, out):
    tmp = out.with_suffix(".tmp.html")
    tmp.write_text(html_text, encoding="utf-8")
    b = pw.chromium.launch(executable_path=os.environ.get("CHROME_PATH") or None)
    p = b.new_page()
    p.goto(tmp.as_uri())
    p.wait_for_timeout(600)
    p.pdf(path=str(out), format="A4", print_background=True,
          margin={"top": "14mm", "bottom": "14mm", "left": "14mm", "right": "14mm"})
    b.close()
    tmp.unlink()


AR_CSS = """
body{font-family:'Noto Naskh Arabic','Cairo',sans-serif;font-size:11.5pt;line-height:1.75;color:#0F172A}
h1,h2,h3{font-family:'Cairo','Noto Naskh Arabic',sans-serif;color:#0B1426}
h1{font-size:20pt;border-bottom:3px solid #22D3EE;padding-bottom:4px}
h2{font-size:14.5pt;color:#0E7490;margin-top:20px;border-right:5px solid #22D3EE;padding-right:8px;page-break-after:avoid}
table{border-collapse:collapse;width:100%;font-size:10pt;margin:8px 0;page-break-inside:avoid}
th{background:#0B1426;color:#fff;padding:5px}td{border:1px solid #CBD5E1;padding:5px}
.ltr{direction:ltr;text-align:left;font-family:'Inter',sans-serif;font-size:9.6pt;background:#F1F5F9;border:1px solid #CBD5E1;
     border-left:4px solid #22D3EE;padding:9px 12px;white-space:pre-wrap;word-break:break-word;line-height:1.5;margin:6px 0}
.f{background:#ECFEFF;border:1px solid #67E8F9;border-radius:8px;padding:8px 12px;margin:8px 0}
.warn{background:#FFF7ED;border-right:5px solid #F59E0B;padding:8px 12px;margin:8px 0}
code{direction:ltr;unicode-bidi:embed;font-family:'DejaVu Sans Mono',monospace;font-size:9pt;background:#F1F5F9;padding:1px 4px}
blockquote{background:#FFF7ED;border-right:5px solid #F59E0B;margin:8px 0;padding:6px 12px}
"""


def md_pdf(pw, md_path, out, title, rtl=True):
    body = markdown.markdown(md_path.read_text(encoding="utf-8"), extensions=["tables"])
    d = "rtl" if rtl else "ltr"
    pdf(pw, f"<html dir='{d}' lang='ar'><head><meta charset='utf-8'><title>{title}</title><style>{AR_CSS}</style></head>"
            f"<body>{body}</body></html>", out)


def box(t):
    return f"<div class='ltr'>{H.escape(t)}</div>"


def start_here(sizes, gallery):
    import json
    hl = json.loads((ROOT / "results" / "v3" / "headline.json").read_text())
    S, E, P, S1, S3 = hl["sens"], hl["extra"], hl["primary"], hl["S1"], hl["S3"]
    stp = hl["robust"]["stripe"]["alloc1_vs_half"]
    pitch = (SUB / "Devpost_Elevator_Pitch.txt").read_text().strip()
    story = (SUB / "Devpost_Project_Story.md").read_text().strip()
    built = ", ".join(l.strip() for l in (SUB / "Built_With.txt").read_text().splitlines() if l.strip())
    caps = {
        "01_title.png": "DoseBlind: which errors can your QA measurement not see? (concept graphic)",
        "02_problem.png": "The problem: a detector array can miss millimetre leaf errors between detector rows (concept illustration)",
        "03_solution.png": "The Blind-Spot Certificate workflow and its pre-registered results",
        "04_app_blind_spots_single_measurement.png": "App screenshot: blind spots (red) with the initial array only",
        "05_app_recommended_policy.png": "App screenshot: certificate with the recommended supplementary measurement",
        "06_app_injected_error_test.png": "App screenshot: a 1 mm leaf error injected in the weakest row, compared across policies (one illustrative plan)",
        "07_example_certificate.png": "Minimum detectable error per leaf row for one synthetic plan, with 0, 1 and 2 extra measurements",
        "08_results_tradeoff.png": "1000 fresh synthetic plans: matched 'always two' with 27% fewer extra measurements; not better than the half shift",
        "09_results_calibration.png": "Predictions made before measuring were calibrated (synthetic confirmatory set)",
        "10_results_robustness_negative.png": "Negative result: weaker on error shapes outside its library (stripes)",
        "11_app_validation_page.png": "App screenshot: V3 validation page",
        "12_architecture.png": "System architecture of the implemented code",
    }
    grows = "".join(f"<tr><td style='direction:ltr'>{g}</td><td style='direction:ltr;text-align:left'>{H.escape(caps.get(g, ''))}</td></tr>" for g in gallery)
    return f"""<html dir='rtl' lang='ar'><head><meta charset='utf-8'><title>START HERE — DoseBlind V3</title><style>{AR_CSS}</style></head><body>
<h1>ابدأ من هنا — دليل تسليم DoseBlind (الإصدار الثالث) على Devpost</h1>
<p>هذا الملف يشرح ماذا تنسخ أو ترفع في كل خانة من نموذج Devpost لهاكاثون <b>STEM for Tomorrow 2026</b>. كل الملفات المذكورة موجودة داخل المجلد <code>DoseBlind_AI_V3_FINAL_SUBMISSION_READY</code>.</p>
<div class='warn'><b>تنبيهات مهمة قبل البدء:</b><br>
• لم نتمكن من فتح صفحة قواعد الهاكاثون مباشرة بسبب قيود الشبكة في بيئة البناء. <b>اقرأ القواعد والموعد النهائي بنفسك على Devpost.</b><br>
• لا يوجد أي رابط عام منشور حتى الآن، ولم نخترع أي رابط. روابط GitHub وYouTube وStreamlit ستنشئها أنت.<br>
• كل النتائج من محاكاة ببيانات اصطناعية. المشروع ليس جهازًا طبيًا.<br>
• الاسم المعروض الآن <b>DoseBlind</b> لأن الإصدار الثالث لا يستخدم تعلمًا آليًا. اسم المستودع بقي <code>DoseBlind-AI</code> للتوافق.</div>

<h2>الفكرة في سطرين</h2>
<p>قبل تسليم الخطة، يحسب DoseBlind <b>شهادة النقاط العمياء</b>: أي أخطاء في أوراق MLC أو الفكين لا يستطيع قياس مصفوفة الكواشف رؤيتها، وأصغر خطأ قابل للاكتشاف في كل موقع، وهل نحتاج 0 أو 1 أو 2 قياس إضافي مُزاح. الحساب فيزيائي حتمي، بلا تعلم آلي.</p>

<h2>محتويات المجلد</h2>
<table><tr><th>المجلد</th><th>المحتوى</th></tr>
<tr><td style='direction:ltr'>01_Devpost_Text/</td><td>الوصف المختصر، وقصة المشروع، وقائمة Built with، وقائمة التحقق</td></tr>
<tr><td style='direction:ltr'>02_Thumbnail/</td><td>الصورة المصغرة 3:2 والشعار</td></tr>
<tr><td style='direction:ltr'>03_Gallery/</td><td>12 صورة للمعرض</td></tr>
<tr><td style='direction:ltr'>04_Video/</td><td>فيديو العرض المروي بالإنجليزية (أقل من دقيقتين)، وملف الترجمة SRT، والنص، ولوحة المشاهد</td></tr>
<tr><td style='direction:ltr'>05_Report_and_Deck/</td><td>التقرير التقني PDF، والعرض التقديمي PPTX وPDF</td></tr>
<tr><td style='direction:ltr'>06_Arabic/</td><td>شرح المشروع بالعربية، وأسئلة الحكام بالعربية والإنجليزية (بصيغتي MD وPDF)</td></tr>
<tr><td style='direction:ltr'>07_Application/DoseBlind-AI/</td><td>المستودع المستقل الكامل مع سجل git، جاهز لـGitHub ولـStreamlit</td></tr>
<tr><td style='direction:ltr'>DoseBlind-AI.bundle</td><td>نسخة git كاملة في ملف واحد</td></tr>
<tr><td style='direction:ltr'>GIT_HISTORY.txt</td><td>سجل التعديلات، ويُثبت أن البروتوكول سُجّل قبل النتائج التأكيدية</td></tr>
<tr><td style='direction:ltr'>DoseBlind_AI_V3_Devpost_Submission.zip</td><td>ملف المعلومات الإضافية ({sizes['devpost']:.1f} ميغابايت، أقل من 35)</td></tr>
<tr><td style='direction:ltr'>DoseBlind_AI_V3_Complete_Project.zip</td><td>أرشيف المشروع الكامل مع الفيديو والوسائط ({sizes['full']:.1f} ميغابايت)</td></tr></table>

<h2>1) Project Name — اسم المشروع</h2>{box('DoseBlind')}

<h2>2) Elevator Pitch — الوصف المختصر (الحد 200 حرف)</h2>
<div class='f'>انسخ النص التالي ({len(pitch)} حرفًا). الملف: <code>01_Devpost_Text/Devpost_Elevator_Pitch.txt</code></div>{box(pitch)}

<h2>3) About the Project — عن المشروع</h2>
<div class='f'>انسخ النص الكامل (Markdown) والصقه في خانة "About the project". الملف: <code>01_Devpost_Text/Devpost_Project_Story.md</code></div>
{box(story)}

<h2>4) Built With — التقنيات</h2>
<div class='f'>أضف الوسوم التالية واحدًا تلو الآخر. الملف: <code>01_Devpost_Text/Built_With.txt</code></div>{box(built)}

<h2>5) Try It Out Links — روابط التجربة</h2>
<div class='warn'>لا يوجد أي رابط عام حاليًا. هذه الخطوة تحتاج تسجيل دخولك أنت، وقرارك بشأن النشر.</div>
<p><b>أ) GitHub:</b> أنشئ مستودعًا جديدًا فارغًا باسم <code>DoseBlind-AI</code> بدون README، ثم نفّذ داخل <code>07_Application/DoseBlind-AI/</code>:</p>
{box('git remote add origin https://github.com/<YOUR-USERNAME>/DoseBlind-AI.git' + chr(10) + 'git push -u origin main')}
<p>إذا أبقيت المستودع Private فلن يستطيع الحكام فتحه. <b>لا ترفعه إلى مستودع ALARAD.</b></p>
<p><b>ب) Streamlit Community Cloud (مجاني):</b> ادخل <code>share.streamlit.io</code>، ثم Create app، واختر المستودع والفرع <code>main</code> والملف <code>app/streamlit_app.py</code>، واختر Python 3.13، ثم Deploy. التفاصيل في <code>DEPLOYMENT.md</code>. جرّبنا مسار التشغيل محليًا بمتصفح آلي على كل الصفحات والأزرار، لكن النشر الفعلي لم يتم.</p>
<p><b>ج) تشغيل محلي:</b> <code>run_app.bat</code> في Windows، أو <code>./run_app.sh</code> في Mac/Linux.</p>

<h2>6) Thumbnail — الصورة المصغرة</h2>
<div class='f'>ارفع <code>02_Thumbnail/doseblind_thumbnail_1500x1000.png</code> (1500×1000، {sizes['thumb']:.0f} كيلوبايت).</div>

<h2>7) Image Gallery — معرض الصور</h2>
<div class='f'>ارفع الصور من <code>03_Gallery/</code> بهذا الترتيب مع الأوصاف. صور "App screenshot" لقطات حقيقية من التطبيق.</div>
<table><tr><th>الملف</th><th>الوصف (Caption)</th></tr>{grows}</table>

<h2>8) Video Demo — الفيديو</h2>
<ol><li>ارفع <code>04_Video/DoseBlind_V3_Demo.mp4</code> إلى YouTube (Public أو Unlisted). المواصفات: 1920×1080، المدة {sizes['video_s']:.0f} ثانية، الحجم {sizes['video']:.1f} ميغابايت.</li>
<li>أضف ملف الترجمة <code>DoseBlind_V3_Demo_subtitles.srt</code> إن أردت، ثم الصق رابط الفيديو في Devpost.</li></ol>
<div class='warn'>التعليق الصوتي اصطناعي، ولّده محرك Piper محليًا بصوت LibriTTS (ترخيص CC BY 4.0). تحققنا آليًا أنه غير صامت، لكن <b>لم يستمع إليه إنسان. استمع إليه كاملًا قبل الرفع.</b> ويمكنك تسجيل صوتك بقراءة <code>Demo_Video_Script.md</code>.</div>

<h2>9) Additional file — الملف الإضافي</h2>
<div class='f'>ارفع <code>DoseBlind_AI_V3_Devpost_Submission.zip</code> ({sizes['devpost']:.1f} ميغابايت). إذا كانت الخانة تقبل PDF فقط، فارفع <code>05_Report_and_Deck/DoseBlind_V3_Technical_Report.pdf</code>.</div>

<h2>10) ما يجب أن تقوله بصدق</h2>
<ul><li>اختُبر على {hl['n_plans']} خطة اصطناعية جديدة، مع بروتوكول سُجّل مسبقًا.</li>
<li>✅ تنبؤات الشهادة معايَرة (ECE {S3['ece']:.4f}، AUC {S3['auc']:.3f}).</li>
<li>✅ التوزيع عالي الضمان طابق أخذ قياسين دائمًا (الحساسية {S['cert_alloc_2'][0]:.3f} مقابل {S['fixed_thirds'][0]:.3f}) مع قياسات إضافية أقل بنسبة {S1['saved_pct']:.0f}%.</li>
<li>❌ الهدف الرئيسي لم يتحقق: لم يكن أفضل من إزاحة نصف المسافة التقليدية (الفرق {P['diff'][0]:+.3f}، وp = {P['p']:.2f}).</li>
<li>❌ قاعدة بسيطة مبنية على مسافة الكواشف حققت معظم التوفير. ومع أخطاء خارج المكتبة (الأشرطة) كان أسوأ ({stp[0]:+.3f}).</li>
<li>لا تدّعِ الأسبقية العالمية، ولا براءة الاختراع، ولا خلوّ المشروع من حقوق الغير، ولا أي فعالية سريرية.</li></ul>

<h2>11) قائمة التحقق النهائية</h2>
<table><tr><th>البند</th><th>الحالة</th></tr>
<tr><td>58 اختبارًا آليًا ناجحًا، واختبار تشغيل كل الصفحات والأزرار</td><td>✅</td></tr>
<tr><td>التقييم التأكيدي المسجل مسبقًا، مع النتائج السلبية</td><td>✅</td></tr>
<tr><td>التقرير، والعرض، والفيديو، والصور، والنصوص العربية</td><td>✅</td></tr>
<tr><td>الاستماع إلى التعليق الصوتي قبل الرفع</td><td>⬜ عليك</td></tr>
<tr><td>قراءة القواعد الرسمية والتأكد من الأهلية والموعد</td><td>⬜ عليك</td></tr>
<tr><td>إنشاء مستودع GitHub ورفع الكود، والنشر على Streamlit (اختياري)</td><td>⬜ عليك</td></tr>
<tr><td>رفع الفيديو على YouTube ولصق الرابط</td><td>⬜ عليك</td></tr>
<tr><td>تعبئة الخانات، وإضافة أعضاء الفريق، والضغط على Submit</td><td>⬜ عليك</td></tr></table>
</body></html>"""


def docs():
    with sync_playwright() as pw:
        md_pdf(pw, SUB / "Arabic_Project_Explanation.md", SUB / "Arabic_Project_Explanation.pdf", "شرح المشروع")
        md_pdf(pw, SUB / "Judges_QA_Bilingual.md", SUB / "Judges_QA_Bilingual.pdf", "Judges Q&A")
    print("Arabic PDFs regenerated in submission/ (commit them, then run without --docs)")


def main():
    if subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True).stdout.strip():
        sys.exit("Working tree not clean: commit first so the bundle and the copies match.")
    if FINAL.exists():
        shutil.rmtree(FINAL)
    d = {k: FINAL / k for k in ["01_Devpost_Text", "02_Thumbnail", "03_Gallery", "04_Video", "05_Report_and_Deck", "06_Arabic", "07_Application"]}
    for p in d.values():
        p.mkdir(parents=True)
    for f in ["Devpost_Elevator_Pitch.txt", "Devpost_Project_Story.md", "Built_With.txt", "Submission_Checklist.md"]:
        shutil.copy(SUB / f, d["01_Devpost_Text"])
    shutil.copy(ROOT / "media/thumbnail/doseblind_thumbnail_1500x1000.png", d["02_Thumbnail"])
    shutil.copy(ROOT / "media/logo/doseblind_mark_transparent.png", d["02_Thumbnail"] / "doseblind_logo_transparent.png")
    shutil.copy(ROOT / "media/logo/doseblind_mark.svg", d["02_Thumbnail"] / "doseblind_logo.svg")
    gallery = sorted(p.name for p in (ROOT / "media/gallery").glob("*.png"))
    for g in gallery:
        shutil.copy(ROOT / "media/gallery" / g, d["03_Gallery"])
    for f in ["DoseBlind_V3_Demo.mp4", "DoseBlind_V3_Demo_subtitles.srt", "Demo_Video_Script.md", "Demo_Storyboard.md"]:
        shutil.copy(SUB / f, d["04_Video"])
    for f in ["DoseBlind_V3_Technical_Report.pdf", "DoseBlind_V3_Pitch_Deck.pptx", "DoseBlind_V3_Pitch_Deck.pdf"]:
        shutil.copy(SUB / f, d["05_Report_and_Deck"])
    for f in ["Arabic_Project_Explanation.md", "Judges_QA_Bilingual.md"]:
        shutil.copy(SUB / f, d["06_Arabic"])

    gitlog = FINAL / "GIT_HISTORY.txt"
    gitlog.write_text("git log of the independent DoseBlind-AI repository. V3: docs/V3_Confirmatory_Protocol.md and\n"
                      "configs/v3_protocol.json (commit 8fd2635) were committed before the confirmatory results (562967b).\n"
                      "V2: docs/Confirmatory_Protocol.md was likewise committed before the V2 confirmatory results.\n\n" +
                      subprocess.run(["git", "log", "--date=iso", "--stat"], cwd=ROOT, capture_output=True, text=True).stdout)
    with sync_playwright() as pw:
        shutil.copy(SUB / "Arabic_Project_Explanation.pdf", d["06_Arabic"])
        shutil.copy(SUB / "Judges_QA_Bilingual.pdf", d["06_Arabic"])

        # Devpost submission ZIP
        items = ["README.md", "LICENSE", "THIRD_PARTY_LICENSES.md", "requirements.txt", "requirements-media.txt", "Dockerfile",
                 ".dockerignore", ".gitignore", "run_app.sh", "run_app.bat", "pytest.ini", "conftest.py", ".streamlit",
                 "app", "simulation", "ai", "experiments", "tests", "configs", "models", "results", "docs", "scripts",
                 "media/logo", "media/thumbnail", "media/infographics", "media/screenshots",
                 "submission/DoseBlind_V3_Technical_Report.pdf", "submission/DoseBlind_V3_Pitch_Deck.pdf",
                 "submission/Devpost_Project_Story.md", "submission/Arabic_Project_Explanation.pdf",
                 "submission/Judges_QA_Bilingual.pdf", "submission/archive_v2/README.md",
                 "submission/Devpost_Elevator_Pitch.txt", "submission/Built_With.txt", "submission/Submission_Checklist.md",
                 "submission/Arabic_Project_Explanation.md", "submission/Judges_QA_Bilingual.md",
                 "submission/Demo_Video_Script.md", "submission/Demo_Storyboard.md",
                 "submission/DoseBlind_V3_Demo_subtitles.srt", "DEPLOYMENT.md"]
        zp = FINAL / "DoseBlind_AI_V3_Devpost_Submission.zip"
        mb = zipdir(zp, items, ROOT, extra=[(gitlog, "GIT_HISTORY.txt")])
        assert mb < 35, mb
        sizes = {"devpost": mb, "thumb": (d["02_Thumbnail"] / "doseblind_thumbnail_1500x1000.png").stat().st_size / 1024,
                 "video": (SUB / "DoseBlind_V3_Demo.mp4").stat().st_size / 1e6,
                 "video_s": float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                                                  "csv=p=0", str(SUB / "DoseBlind_V3_Demo.mp4")],
                                                 capture_output=True, text=True).stdout)}

    # independent git repository: bundle + working copy with history (GitHub / Streamlit Cloud ready)
    bundle = FINAL / "DoseBlind-AI.bundle"
    subprocess.run(["git", "bundle", "create", str(bundle), "--all"], cwd=ROOT, check=True, capture_output=True)
    subprocess.run(["git", "clone", "-q", str(bundle), str(d["07_Application"] / "DoseBlind-AI")], check=True)
    subprocess.run(["git", "remote", "remove", "origin"], cwd=d["07_Application"] / "DoseBlind-AI", check=True)
    full = zipdir(FINAL / "DoseBlind_AI_V3_Complete_Project.zip", [p.name for p in ROOT.iterdir()], ROOT,
                  extra=[(gitlog, "GIT_HISTORY.txt"), (bundle, "DoseBlind-AI.bundle")])
    sizes["full"] = full
    with sync_playwright() as pw:
        pdf(pw, start_here(sizes, gallery), FINAL / "START_HERE.pdf")
    print(f"Devpost ZIP {sizes['devpost']:.1f} MB | complete ZIP {full:.1f} MB")


if __name__ == "__main__":
    docs() if "--docs" in sys.argv else main()
