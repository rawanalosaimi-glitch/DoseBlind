"""Assemble ../FINAL_SUBMISSION_READY: Devpost ZIP, START_HERE.pdf (Arabic), Arabic PDFs, complete project ZIP.

Usage: CHROME_PATH=/opt/pw-browsers/chromium python scripts/package_final.py
"""
import html as H
import os
import pathlib
import shutil
import zipfile

import markdown
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parents[1]
FINAL = ROOT.parent / "FINAL_SUBMISSION_READY"
SUB = ROOT / "submission"
EXCL_DIRS = {".venv", "__pycache__", ".pytest_cache", "video_frames"}


def zipdir(out, items, base, skip_ext=()):
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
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
    pitch = (SUB / "Devpost_Elevator_Pitch.txt").read_text().strip()
    story = (SUB / "Devpost_Project_Story.md").read_text().strip()
    built = ", ".join(l.strip() for l in (SUB / "Built_With.txt").read_text().splitlines() if l.strip())
    caps = {
        "01_title.png": "DoseBlind AI — where should the next QA measurement go? (concept graphic)",
        "02_problem.png": "The problem: detector arrays only see dose where detectors are (concept illustration)",
        "03_solution.png": "Our approach: measure, estimate missed-deviation risk, rank array shifts, re-measure",
        "04_app_initial_measurement.png": "App screenshot: reference dose, initial detector array and residuals",
        "05_app_ai_risk_and_recommendation.png": "App screenshot: AI risk map of undetected deviations and recommended shift",
        "06_app_comparison.png": "App screenshot: retrospective strategy comparison for one illustrative scenario",
        "07_app_ground_truth_view.png": "App screenshot: ground truth shown for teaching only (never used by the AI)",
        "08_results_sensitivity.png": "Held-out results: sensitivity of each strategy with 95% CIs (synthetic data)",
        "09_results_paired.png": "Paired comparison: AI beats random shifts; vs half-spacing shift not significant",
        "10_example_scenario.png": "Inside one scenario (illustrative, not representative)",
        "11_app_validation_page.png": "App screenshot: Performance & Validation page",
        "12_architecture.png": "System architecture of the implemented code",
    }
    grows = "".join(f"<tr><td style='direction:ltr'>{g}</td><td style='direction:ltr;text-align:left'>{H.escape(caps.get(g, ''))}</td></tr>" for g in gallery)
    return f"""<html dir='rtl' lang='ar'><head><meta charset='utf-8'><title>START HERE — DoseBlind AI</title><style>{AR_CSS}</style></head><body>
<h1>ابدأ من هنا — دليل تسليم DoseBlind AI على Devpost</h1>
<p>هذا الملف يشرح بالضبط ماذا تنسخ أو ترفع في كل خانة من نموذج Devpost لهاكاثون <b>STEM for Tomorrow 2026</b>. كل الملفات المذكورة موجودة داخل مجلد <code>FINAL_SUBMISSION_READY</code>.</p>
<div class='warn'><b>تنبيهات مهمة قبل البدء:</b><br>
• لم نتمكن من فتح صفحة الهاكاثون وقواعدها مباشرة (قيود الشبكة في بيئة البناء). المعلومات التالية مأخوذة من نتائج محرك البحث: آخر موعد للتسليم <b>18 ديسمبر 2026، الساعة 11:59 مساءً بتوقيت PST</b>. <b>اقرأ صفحة القواعد بنفسك</b>: <code>https://stem-for-tomorrow.devpost.com/rules</code><br>
• لا يوجد أي رابط عام منشور حتى الآن. لم نخترع أي رابط. الروابط ستنشئها أنت (GitHub / YouTube / Streamlit).<br>
• كل النتائج من محاكاة ببيانات اصطناعية. المشروع ليس جهازًا طبيًا.</div>

<h2>محتويات المجلد</h2>
<table><tr><th>المجلد</th><th>المحتوى</th></tr>
<tr><td style='direction:ltr'>01_Devpost_Text/</td><td>نص الـElevator pitch، قصة المشروع، قائمة Built with</td></tr>
<tr><td style='direction:ltr'>02_Thumbnail/</td><td>الصورة المصغرة 3:2</td></tr>
<tr><td style='direction:ltr'>03_Gallery/</td><td>12 صورة للمعرض (كل صورة أقل من 5 ميغابايت)</td></tr>
<tr><td style='direction:ltr'>04_Video/</td><td>فيديو العرض MP4 + ترجمة SRT + نص الرواية + لوحة المشاهد</td></tr>
<tr><td style='direction:ltr'>05_Report_and_Deck/</td><td>التقرير العلمي PDF + العرض التقديمي PPTX/PDF</td></tr>
<tr><td style='direction:ltr'>06_Arabic/</td><td>شرح المشروع بالعربية + أسئلة الحكام بالعربية والإنجليزية (MD وPDF)</td></tr>
<tr><td style='direction:ltr'>07_Application/DoseBlind-AI/</td><td>المشروع الكامل الجاهز لـGitHub والتشغيل والنشر</td></tr>
<tr><td style='direction:ltr'>DoseBlind_AI_Devpost_Submission.zip</td><td>ملف المعلومات الإضافية للتسليم ({sizes['devpost']:.1f} ميغابايت، أقل من 35)</td></tr>
<tr><td style='direction:ltr'>DoseBlind_AI_Complete_Project.zip</td><td>أرشيف المشروع الكامل مع الفيديو والوسائط</td></tr></table>

<h2>1) Project Name — اسم المشروع</h2>
<div class='f'>انسخ هذا النص كما هو:</div>{box('DoseBlind AI')}

<h2>2) Elevator Pitch — الوصف المختصر (حد 200 حرف)</h2>
<div class='f'>انسخ النص التالي ({len(pitch)} حرفًا). الملف: <code>01_Devpost_Text/Devpost_Elevator_Pitch.txt</code></div>{box(pitch)}

<h2>3) About the Project — عن المشروع</h2>
<div class='f'>انسخ النص الكامل التالي (بصيغة Markdown) والصقه في خانة "About the project". الملف نفسه: <code>01_Devpost_Text/Devpost_Project_Story.md</code> (الأسهل أن تفتح الملف وتنسخ كل محتواه).</div>
{box(story)}

<h2>4) Built With — التقنيات المستخدمة</h2>
<div class='f'>أضف هذه الوسوم واحدًا تلو الآخر في خانة Built with (كلها مستخدمة فعليًا). الملف: <code>01_Devpost_Text/Built_With.txt</code></div>{box(built)}

<h2>5) Try It Out Links — روابط التجربة</h2>
<div class='warn'>لا يوجد حاليًا رابط عام موثّق. لم نخترع أي رابط. <b>تحتاج هذه الخطوة تسجيل دخولك أنت.</b></div>
<p><b>أ) رابط GitHub (موصى به، 5 دقائق):</b></p>
<ol><li>ادخل github.com ← New repository ← الاسم: <code>DoseBlind-AI</code> ← Public (إذا كنت موافقًا على النشر العام) ← Create.</li>
<li>اختر "uploading an existing file" واسحب <b>محتويات</b> المجلد <code>07_Application/DoseBlind-AI/</code> (أو فك ضغط <code>DoseBlind_AI_Complete_Project.zip</code>). إذا كان الرفع عبر المتصفح ثقيلًا: من الطرفية داخل المجلد نفّذ:</li></ol>
{box('git init && git add . && git commit -m "DoseBlind AI" && git branch -M main\ngit remote add origin https://github.com/<YOUR-USERNAME>/DoseBlind-AI.git\ngit push -u origin main')}
<p>ثم الصق في Devpost الرابط: <code>https://github.com/&lt;YOUR-USERNAME&gt;/DoseBlind-AI</code> (بعد التأكد أنه يفتح).</p>
<p><b>ب) رابط تطبيق مباشر (اختياري، مجاني):</b> بعد رفع GitHub ادخل <code>share.streamlit.io</code> ← سجّل بحساب GitHub ← New app ← اختر المستودع، الفرع <code>main</code>، الملف الرئيسي <code>app/streamlit_app.py</code> ← Advanced settings: Python 3.13 ← Deploy. انتظر حتى يعمل، افتحه وجرّبه، ثم الصق رابطه.</p>
<p><b>ج) تشغيل محلي (للحكام أو لك):</b> Windows: انقر مرتين على <code>run_app.bat</code>. Mac/Linux: <code>./run_app.sh</code>. يتطلب Python 3.10 أو أحدث.</p>

<h2>6) Project Thumbnail — الصورة المصغرة</h2>
<div class='f'>ارفع: <code>02_Thumbnail/doseblind_thumbnail_1500x1000.png</code> — المقاس 1500×1000 (نسبة 3:2)، PNG، الحجم {sizes['thumb']:.0f} كيلوبايت.</div>

<h2>7) Image Gallery — معرض الصور</h2>
<div class='f'>ارفع الصور من <code>03_Gallery/</code> بهذا الترتيب، والصق الوصف الإنجليزي لكل صورة إن طُلب. كل الصور 1500×1000 وأقل من 5 ميغابايت. صور "App screenshot" لقطات حقيقية من التطبيق العامل، والصور الأخرى رسوم توضيحية أو نتائج حقيقية مكتوب عليها ذلك.</div>
<table><tr><th>الملف</th><th>الوصف (Caption)</th></tr>{grows}</table>

<h2>8) Video Demo — فيديو العرض</h2>
<div class='f'>Devpost يطلب <b>رابط</b> YouTube أو Vimeo (لا يقبل رفع الملف مباشرة عادة).</div>
<ol><li>ارفع <code>04_Video/DoseBlind_AI_Demo.mp4</code> (1920×1080، مدته دقيقتان و28 ثانية، {sizes['video']:.1f} ميغابايت) إلى YouTube واختر Public أو Unlisted.</li>
<li>(اختياري) أضف الترجمة من <code>04_Video/DoseBlind_AI_Demo_subtitles.srt</code>.</li>
<li>الفيديو مركّب من لقطات حقيقية للتطبيق ونتائج حقيقية، والنص مكتوب على الشاشة <b>بدون صوت</b>. يُفضَّل أن تسجّل صوتك وأنت تقرأ <code>04_Video/Demo_Video_Script.md</code>.</li>
<li>الصق رابط الفيديو في خانة Video demo link.</li></ol>
<p class='warn'>تحقق من حد مدة الفيديو في قواعد الهاكاثون. فعالية أخرى للجهة نفسها طلبت 1–2 دقيقة. إذا كان الحد دقيقتين، احذف مشهدًا أو مشهدين (مثل صفحة AI Analysis وبطاقة النهاية) أو سجّل نسخة أقصر.</p>

<h2>9) Additional Information File — ملف المعلومات الإضافية</h2>
<div class='f'>إذا وُجدت خانة رفع ملف: ارفع <code>DoseBlind_AI_Devpost_Submission.zip</code> ({sizes['devpost']:.1f} ميغابايت). يحتوي الكود المصدري، النموذج المدرَّب، كود التدريب، النتائج، التوثيق، التقرير العلمي، والشرح العربي. إذا كانت الخانة تقبل PDF فقط ارفع <code>05_Report_and_Deck/DoseBlind_AI_Technical_Report.pdf</code>.</div>

<h2>10) Final Submission Checklist — قائمة التحقق النهائية</h2>
<table><tr><th>البند</th><th>الحالة</th></tr>
<tr><td>التطبيق يعمل ومختبَر (43 اختبارًا ناجحًا + تثبيت نظيف)</td><td>✅ جاهز</td></tr>
<tr><td>النموذج المدرَّب + كود التدريب + النتائج الحقيقية</td><td>✅ جاهز</td></tr>
<tr><td>التقرير العلمي PDF + العرض PPTX + الفيديو MP4 + الصور</td><td>✅ جاهز</td></tr>
<tr><td>ملف ZIP أقل من 35 ميغابايت</td><td>✅ {sizes['devpost']:.1f} ميغابايت</td></tr>
<tr><td>قراءة القواعد الرسمية والتأكد من الأهلية والموعد</td><td>⬜ عليك</td></tr>
<tr><td>رفع الفيديو على YouTube ولصق الرابط</td><td>⬜ عليك</td></tr>
<tr><td>إنشاء مستودع GitHub ولصق الرابط (ونشر Streamlit اختياريًا)</td><td>⬜ عليك</td></tr>
<tr><td>تعبئة الخانات 1–9 أعلاه، إضافة أعضاء الفريق، الضغط على Submit قبل الموعد</td><td>⬜ عليك</td></tr>
<tr><td>التدرب على العرض وأسئلة الحكام (<code>06_Arabic/</code>)</td><td>⬜ عليك</td></tr></table>

<h2>ما يجب أن تقوله بصدق</h2>
<p>في محاكاة على 600 سيناريو اختبار مستقل: الحساسية 0.813 بقياس واحد، و0.900 مع إزاحة نصف المسافة، و0.908 مع توجيه الذكاء الاصطناعي. الفرق مع إزاحة نصف المسافة <b>غير دال إحصائيًا</b>، والتفوق على الإزاحة العشوائية دال. لا تدّعِ الأسبقية العالمية ولا الفعالية السريرية ولا براءة الاختراع.</p>
</body></html>"""


def main():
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
    for f in ["DoseBlind_AI_Demo.mp4", "DoseBlind_AI_Demo_subtitles.srt", "Demo_Video_Script.md", "Demo_Storyboard.md"]:
        shutil.copy(SUB / f, d["04_Video"])
    for f in ["DoseBlind_AI_Technical_Report.pdf", "DoseBlind_AI_Pitch_Deck.pptx", "DoseBlind_AI_Pitch_Deck.pdf"]:
        shutil.copy(SUB / f, d["05_Report_and_Deck"])
    for f in ["Arabic_Project_Explanation.md", "Judges_QA_Bilingual.md"]:
        shutil.copy(SUB / f, d["06_Arabic"])

    with sync_playwright() as pw:
        md_pdf(pw, SUB / "Arabic_Project_Explanation.md", SUB / "Arabic_Project_Explanation.pdf", "شرح المشروع")
        md_pdf(pw, SUB / "Judges_QA_Bilingual.md", SUB / "Judges_QA_Bilingual.pdf", "Judges Q&A")
        shutil.copy(SUB / "Arabic_Project_Explanation.pdf", d["06_Arabic"])
        shutil.copy(SUB / "Judges_QA_Bilingual.pdf", d["06_Arabic"])

        # Devpost submission ZIP (also saved as submission/DoseBlind_AI_Submission.zip)
        items = ["README.md", "LICENSE", "THIRD_PARTY_LICENSES.md", "requirements.txt", "requirements-media.txt", "Dockerfile",
                 ".dockerignore", ".gitignore", "run_app.sh", "run_app.bat", "pytest.ini", "conftest.py", ".streamlit",
                 "app", "simulation", "ai", "experiments", "tests", "configs", "models", "results", "docs", "scripts",
                 "media/logo", "media/thumbnail", "media/infographics", "media/screenshots",
                 "submission/DoseBlind_AI_Technical_Report.pdf", "submission/Devpost_Project_Story.md",
                 "submission/Devpost_Elevator_Pitch.txt", "submission/Built_With.txt", "submission/Submission_Checklist.md",
                 "submission/Arabic_Project_Explanation.md", "submission/Judges_QA_Bilingual.md",
                 "submission/Demo_Video_Script.md", "submission/Demo_Storyboard.md", "submission/DoseBlind_AI_Demo_subtitles.srt"]
        zp = SUB / "DoseBlind_AI_Submission.zip"
        mb = zipdir(zp, items, ROOT)
        assert mb < 35, mb
        shutil.copy(zp, FINAL / "DoseBlind_AI_Devpost_Submission.zip")
        sizes = {"devpost": mb, "thumb": (d["02_Thumbnail"] / "doseblind_thumbnail_1500x1000.png").stat().st_size / 1024,
                 "video": (SUB / "DoseBlind_AI_Demo.mp4").stat().st_size / 1e6}
        pdf(pw, start_here(sizes, gallery), FINAL / "START_HERE.pdf")
    shutil.copy(FINAL / "START_HERE.pdf", SUB / "START_HERE.pdf")

    # application copy (GitHub-ready) and complete archive
    shutil.copytree(ROOT, d["07_Application"] / "DoseBlind-AI",
                    ignore=shutil.ignore_patterns(".venv", "__pycache__", ".pytest_cache", "video_frames", "*.zip"))
    full = zipdir(FINAL / "DoseBlind_AI_Complete_Project.zip", [p.name for p in ROOT.iterdir()], ROOT)
    print(f"Devpost ZIP {sizes['devpost']:.1f} MB | complete ZIP {full:.1f} MB")


if __name__ == "__main__":
    main()
