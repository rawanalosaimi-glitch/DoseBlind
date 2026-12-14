# أسئلة الحكام المتوقعة — Judges Q&A (DoseBlind V3)

كل الأرقام من مجموعة الاختبار التأكيدية المسجلة مسبقًا (بيانات اصطناعية). / All numbers come from the pre-registered confirmatory set (synthetic data).

## 1. ما الجديد في DoseBlind؟
شهادة لكل خطة، قبل التسليم، تبيّن أصغر خطأ في أوراق MLC أو الفكين يستطيع القياس اكتشافه في كل موقع، وأين توجد النقاط العمياء، وهل نحتاج 0 أو 1 أو 2 قياس إضافي. لا ندّعي الأسبقية العالمية؛ المكوّنات معروفة، وما يميزنا هو الناتج والتقييم.

<div class='ltr'><b>Q: What is new in DoseBlind?</b>
A: A per-plan, pre-delivery certificate: the minimum detectable MLC/jaw error at each location, where the blind spots are, and whether 0, 1 or 2 extra shifted measurements are needed. We make no worldwide-originality claim: the components are known; the output and its evaluation are our contribution.</div>

## 2. هل هو أفضل من إزاحة نصف المسافة التقليدية؟
لا. الهدف الرئيسي لم يتحقق: الفرق +0.006 (من -0.002 إلى +0.014)، وp = 0.27.

<div class='ltr'><b>Q: Is it better than the conventional half-spacing shift?</b>
A: No. The primary endpoint was not met: +0.006 [-0.002, +0.014], p = 0.27.</div>

## 3. إذن ما الفائدة العملية؟
معلومة صريحة عمّا لا يراه القياس، وتنبؤات معايَرة (ECE 0.006)، وتوفير 27% من القياسات الإضافية مقارنةً بأخذ قياسين دائمًا، دون فقدان حساسية في مجموعة الاختبار الرئيسية.

<div class='ltr'><b>Q: Then what is the practical value?</b>
A: Explicit information about what the measurement cannot see, calibrated predictions (ECE 0.006), and 27% fewer extra measurements than always taking two, without lost sensitivity on the primary test set.</div>

## 4. لماذا لا يوجد ذكاء اصطناعي؟
جرّبناه في الإصدار الثاني (نموذج مُدرَّب) ولم يتفوق على الإزاحة القياسية. الحساب الفيزيائي هنا دقيق وسريع وقابل للتفسير، فلا داعي لتعلم آلي لا يضيف قيمة.

<div class='ltr'><b>Q: Why is there no AI?</b>
A: We tested a trained model in V2 and it did not beat the standard shift. Here the physics calculation is accurate, fast and explainable; ML would add no value.</div>

## 5. كيف تضمنون أنكم لم تضبطوا النتائج؟
العتبات جُمِّدت على بيانات التطوير، والبروتوكول والبصمات سُجّلت في git قبل توليد بيانات الاختبار، والاختبار نُفّذ مرة واحدة. سجل git موجود في الملفات.

<div class='ltr'><b>Q: How do you know you did not tune to the test data?</b>
A: Thresholds were frozen on development data; the protocol and hashes were committed to git before the test data were generated; the test was run once. The git history is included.</div>

## 6. ما أكبر نقطة ضعف؟
يعتمد على مكتبة الأخطاء. مع الأخطاء الشريطية خسر حساسية مقارنةً بنصف المسافة (-0.039). والبيانات كلها اصطناعية.

<div class='ltr'><b>Q: What is the biggest weakness?</b>
A: It depends on its error library. On stripe errors it lost sensitivity against the half shift (-0.039). All data are synthetic.</div>

## 7. هل يمكن استخدامه سريريًا؟
لا. هو نموذج بحثي، وليس جهازًا طبيًا. يحتاج بيانات حقيقية وسجلات الأجهزة ودراسة على مجسّم (phantom) ومراجعة تنظيمية.

<div class='ltr'><b>Q: Can it be used clinically?</b>
A: No. It is a research prototype, not a medical device. It would need real data, machine logs, a phantom study and regulatory review.</div>

## 8. هل بحثتم عن أعمال مشابهة؟ هل هو محمي ببراءة؟
أجرينا بحثًا معقولًا (منشورات، وعناوين براءات، وGitHub، وDevpost)، ولم نجد الآلية نفسها في ما وصلنا إليه. البحث ليس شاملًا ولا قانونيًا، ولا ندّعي خلوّ المشروع من حقوق الغير. لا نسعى إلى براءة اختراع.

<div class='ltr'><b>Q: Did you check for similar work? Is it patented?</b>
A: We did a reasonable search (publications, patent titles, GitHub, Devpost) and did not find the same mechanism in what we could access. It was not exhaustive or legal; we claim no clearance. We are not seeking a patent.</div>

## 9. هل وجود شهادة بلا نقاط عمياء يعني أن الخطة آمنة؟
لا. يعني فقط أن أخطاء المكتبة بحجم 1 مم أو أكثر تُكتشف باحتمال عالٍ في المحاكاة. قد توجد أخطاء أخرى.

<div class='ltr'><b>Q: Does a certificate with no blind spots mean the plan is safe?</b>
A: No. It only means library errors of 1 mm or more would be detected with high probability in simulation. Other errors can exist.</div>

## 10. ما الخطوة التالية؟
مكتبة أخطاء من سجلات الأجهزة الحقيقية، ثم قياسات حقيقية ودراسة على مجسّم، ثم التوسع إلى الأقواس والمصفوفات ثلاثية الأبعاد.

<div class='ltr'><b>Q: What is next?</b>
A: An error library from real machine logs, real measurements and a phantom study, then arcs and 3-D arrays.</div>
