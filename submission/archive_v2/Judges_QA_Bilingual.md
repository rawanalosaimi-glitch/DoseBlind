# Judges' Questions & Answers / أسئلة الحكام وإجاباتها

All numbers come from `results/summary_metrics.json`. Unless stated otherwise they refer to the **pre-registered confirmatory set**: 600 independent synthetic scenarios with 938 deviations.
جميع الأرقام من ملف النتائج. ما لم يُذكر غير ذلك فهي من **مجموعة التحقق التأكيدية المسجَّلة مسبقًا**: 600 سيناريو اصطناعي مستقل فيها 938 انحرافًا.

---

### 1. What is your main result? / ما النتيجة الرئيسية؟
**EN:** A negative (null) result. On independent data, AI-guided selection reached a sensitivity of 0.906, against 0.907 for the standard half-spacing shift. The difference is −0.001 (95% CI −0.012 to +0.010, scenario-level p = 1.0). AI was **not better** than the simple standard method. One extra measurement of any kind helped a lot: sensitivity rose from 0.830 to about 0.90.
**AR:** النتيجة سلبية (محايدة). على البيانات المستقلة كانت حساسية الاختيار بالذكاء الاصطناعي 0.906، مقابل 0.907 لإزاحة نصف المسافة القياسية. الفرق −0.001 (فترة ثقة 95% من −0.012 إلى +0.010، وقيمة p على مستوى السيناريو = 1.0). أي أن الذكاء الاصطناعي **لم يكن أفضل** من الطريقة القياسية البسيطة. أما القياس الإضافي، أيًّا كان، فقد أفاد كثيرًا: ارتفعت الحساسية من 0.830 إلى نحو 0.90.

### 2. So is the AI "at least comparable" or "equivalent"? / هل هو "مكافئ" إذن؟
**EN:** We are careful here. "Not significantly different" does **not** prove equivalence. Before the run we pre-specified a ±2-percentage-point margin, which is arbitrary for a simulation. The whole 95% CI (−0.012 to +0.010) lies inside it. So the correct statement is: **no statistically significant difference was demonstrated**, and within that pre-specified margin the AI added no measurable benefit.
**AR:** نحن حذرون هنا. "عدم وجود فرق دال إحصائيًا" **لا يُثبت** التكافؤ. حدّدنا مسبقًا هامشًا قدره ±2 نقطة مئوية، وهو هامش اعتباطي في سياق المحاكاة. فترة الثقة كاملة (−0.012 إلى +0.010) تقع داخله. لذلك العبارة الصحيحة هي: **لم يثبت وجود فرق دال إحصائيًا**، وضمن ذلك الهامش المحدد مسبقًا لم يضف الذكاء الاصطناعي فائدة قابلة للقياس.

### 3. The AI was inconclusive in 586 of 600 scenarios. Is it useful at all? / الذكاء الاصطناعي كان غير حاسم في 586 من 600 سيناريو. هل له فائدة أصلًا؟
**EN:** Its practical usefulness is limited, and we say so. In 98% of scenarios the model reported one of two things: "low evidence" (maximum risk < 0.1 everywhere) or "not distinguishable" (its best shift scores less than 1.05× the half-spacing shift). This was usually correct, because only 159 of 938 deviations were missed by the first measurement. But it means the tool usually only tells you "use the standard shift". In the 14 "ok" scenarios the AI rescued more missed deviations (0.59 vs 0.35, from just 17 deviations). On the stress set the opposite happened, so this is not evidence. A conservative "AI-gated" policy follows the AI only when the status is "ok". It reached 0.912 vs 0.907 (p = 0.31), which is also not significant. Today, its main value is transparency about uncertainty and a reproducible test bed, not better detection.
**AR:** فائدته العملية محدودة، ونقول ذلك صراحة. في 98% من السيناريوهات أبلغ النموذج بأحد أمرين: "دليل ضعيف" (أقصى خطر أقل من 0.1 في كل مكان)، أو "غير مميَّز" (أفضل إزاحة عنده أقل من 1.05 ضعف إزاحة نصف المسافة). كان ذلك صحيحًا غالبًا، لأن 159 انحرافًا فقط من 938 فاتت القياس الأول. لكنه يعني أن الأداة في الغالب تقول فقط "استخدم الإزاحة القياسية". في الـ14 سيناريو التي كانت حالتها "ok" استدرك الذكاء الاصطناعي أكثر (0.59 مقابل 0.35، من 17 انحرافًا فقط). في مجموعة الإجهاد حدث العكس، لذا هذا ليس دليلًا. سياسة "AI-gated" المحافظة تتبع الذكاء الاصطناعي فقط عند حالة "ok". حققت 0.912 مقابل 0.907 (p = 0.31)، وهذا أيضًا غير دال. قيمته اليوم هي الشفافية بشأن عدم اليقين وتوفير بيئة اختبار قابلة لإعادة الإنتاج، وليست كشفًا أفضل.

### 4. Earlier you reported AI beating random shifts. What happened? / ذكرتم سابقًا تفوقًا على الإزاحة العشوائية، ماذا حدث؟
**EN:** That came from our first test set, which was **not independent**. We had used it while fixing a failed first version: we changed the label, the noise range and a tie-breaker weight after seeing its results. We therefore froze everything, committed a written protocol to git, and evaluated once on 600 brand-new scenarios. The advantage over random shifts fell from +0.031 (p < 0.001) to +0.010 (p = 0.28, Holm-adjusted 0.85). It did not replicate. Both results are reported.
**AR:** جاء ذلك من مجموعة الاختبار الأولى، وهي **غير مستقلة**. استخدمناها أثناء إصلاح نسخة أولى فاشلة: غيّرنا التسمية ونطاق الضوضاء ووزن ترجيح بعد رؤية نتائجها. لذلك جمّدنا كل شيء، وسجلنا بروتوكولًا مكتوبًا في git، ثم قيّمنا مرة واحدة على 600 سيناريو جديد تمامًا. انخفض التفوق على العشوائي من +0.031 (p < 0.001) إلى +0.010 (p = 0.28، وبعد تصحيح Holm 0.85). أي أنه لم يتكرر. نعرض النتيجتين كلتيهما.

### 5. Were your final test scenarios really independent of development? / هل كانت سيناريوهات الاختبار النهائية مستقلة فعلًا عن التطوير؟
**EN:** The confirmatory scenarios (seeds 6,000,000+ and 7,000,000+) were generated only after the protocol was committed. The git history shows the order: snapshot → protocol → results. Model, thresholds and configuration were frozen and identified by SHA-256 hash. One disclosure: a 9-scenario code smoke test accidentally ran on an *earlier* choice of seeds. Its output was discarded unseen, and we moved the confirmatory set to never-used seeds. The model was never trained, selected or calibrated on any test data.
**AR:** سيناريوهات التحقق التأكيدي (البذور من 6,000,000 و7,000,000 فما فوق) وُلِّدت فقط بعد تسجيل البروتوكول. سجل git يُظهر الترتيب: لقطة ← بروتوكول ← نتائج. النموذج والعتبات والإعدادات مجمّدة ومعرّفة ببصمة SHA-256. إفصاح واحد: اختبار تشغيلي للكود من 9 سيناريوهات جرى بالخطأ على بذور اختيرت سابقًا. حُذفت مخرجاته دون الاطلاع عليها، ونقلنا المجموعة التأكيدية إلى بذور لم تُستخدم قط. ولم يُدرَّب النموذج أو يُختر أو يُعاير على أي بيانات اختبار.

### 6. Is the McNemar test valid when one scenario has several deviations? / هل اختبار McNemar صالح مع وجود عدة انحرافات في السيناريو الواحد؟
**EN:** Not strictly. Up to 3 deviations share one scenario, so they share one shift, one noise level and one field. Their outcomes are correlated, which violates McNemar's assumption of independent pairs. Inference now uses the scenario as the unit, through a paired sign-flip randomisation test and the clustered McNemar test of Durkalski et al. (2003). The confidence intervals already used a cluster bootstrap. The naive test is still shown, labelled "reference only". Few scenarios had more than one discordant deviation, so the p-values changed only moderately. It was the fresh data that changed the conclusions.
**AR:** ليس تمامًا. قد تقع حتى 3 انحرافات في سيناريو واحد، فتشترك في الإزاحة نفسها والضوضاء نفسها والحقل نفسه. نتائجها مترابطة، وهذا يخالف افتراض الاستقلال في McNemar. الاستدلال الآن يعتمد السيناريو وحدةً للتحليل، عبر اختبار عشوائي بقلب الإشارات، واختبار McNemar العنقودي (Durkalski 2003). فترات الثقة كانت أصلًا بـ bootstrap عنقودي. ما زال الاختبار البسيط معروضًا للمرجعية فقط. قليل من السيناريوهات احتوى أكثر من انحراف متباين، لذا تغيّرت قيم p بشكل محدود. ما غيّر الاستنتاجات هو البيانات الجديدة.

### 7. Is this novel? / هل الفكرة جديدة؟
**EN:** We do not claim it is the first. Several close lines of work exist:
- array measurements shifted by a fixed half spacing and then merged;
- AI that predicts QA outcomes;
- AI that super-resolves sparse array data, including conference abstracts and a university licensing listing.

In our limited search we did not find a learned, per-measurement choice of a whole-array translation. Without full-text and patent databases, that does not establish novelty. Our contribution is the open, pre-registered evaluation and its honest null result.
**AR:** لا ندّعي الأسبقية. توجد أعمال قريبة عدة:
- قياسات مصفوفة مُزاحة بنصف المسافة إزاحةً ثابتة ثم مدمجة؛
- ذكاء اصطناعي يتنبأ بنتائج الـQA؛
- ذكاء اصطناعي يرفع دقة بيانات المصفوفات المتفرقة، ومنها ملخصات مؤتمرات وإعلان ترخيص جامعي.

في بحثنا المحدود لم نجد اختيارًا متعلَّمًا لإزاحة المصفوفة لكل قياس على حدة. لكن دون قواعد النصوص الكاملة وبراءات الاختراع لا يُثبت ذلك الأسبقية. مساهمتنا هي التقييم المفتوح المسجَّل مسبقًا ونتيجته الصادقة.

### 8. What existing research is closest? / ما أقرب الأبحاث الموجودة؟
**EN:**
- Shifted-and-merged arrays: seven29/OCTAVIUS, MapCHECK 2 and MatriXX studies.
- ML "virtual QA", which predicts gamma passing rates.
- Deep-learning error detection with low-resolution arrays (2024).
- Neural super-resolution from sparse arrays: ASTRO 2025 and ESTRO 2026 abstracts.

See `docs/Novelty_and_Prior_Art_Matrix.md`.
**AR:**
- دمج قياس ثانٍ مُزاح: دراسات seven29/OCTAVIUS وMapCHECK 2 وMatriXX.
- "QA افتراضي" بتعلم الآلة يتنبأ بنسبة نجاح غاما.
- كشف الأخطاء بالتعلم العميق من مصفوفات منخفضة الدقة (2024).
- رفع الدقة بالشبكات العصبية من مصفوفات متفرقة: ملخصات ASTRO 2025 وESTRO 2026.

### 9. Why do you need AI? Isn't the half-spacing shift enough? / لماذا الذكاء الاصطناعي؟ أليست إزاحة نصف المسافة كافية؟
**EN:** Our results say the half-spacing shift **is** enough in this simulation. AI could only add value if the first measurement carried usable clues about where a missed deviation is. Our model found such clues rarely. The ground-truth oracle shows about 4 points of headroom (0.947), so better signals might exist, but we did not find them.
**AR:** نتائجنا تقول إن إزاحة نصف المسافة **كافية** في هذه المحاكاة. لا يضيف الذكاء الاصطناعي قيمة إلا إذا حمل القياس الأول دلائل مفيدة على مكان الانحراف الفائت. نموذجنا وجد هذه الدلائل نادرًا. الـOracle يُظهر هامشًا نظريًا قدره نحو 4 نقاط (0.947)، لكننا لم نصل إليه.

### 10. Is it really machine learning or just rules? / هل هو تعلم آلة فعلًا أم قواعد ثابتة؟
**EN:** The risk model is trained: an ensemble of 5 gradient-boosted tree classifiers fitted on 1.2 million labelled points from 800 scenarios, with model selection and isotonic calibration on separate validation data. The shift optimiser is a transparent rule. As an ablation, it is also tested with hand-crafted (non-learned) weights, and those did as well as the AI.
**AR:** نموذج الخطر مُدرَّب: مجموعة من 5 نماذج أشجار معززة على 1.2 مليون نقطة مُعلَّمة من 800 سيناريو، مع اختيار النموذج والمعايرة على بيانات تحقق منفصلة. خوارزمية اختيار الإزاحة قاعدة شفافة. للمقارنة اختُبرت أيضًا بأوزان يدوية غير متعلمة، وأدّت بنفس جودة الذكاء الاصطناعي.

### 11. How did you prevent data leakage? / كيف منعتم تسرب البيانات؟
**EN:**
- (a) Splits are by whole scenario, with disjoint seed ranges.
- (b) The AI receives an `Observation` containing only the plan and the measurements.
- (c) Automated tests check that the AI code never references ground truth, and that changing the hidden truth after measuring does not change any AI input.
- (d) No test data were used for model selection or calibration.
- (e) The *design-level* leakage through re-use of the first test set was handled with the pre-registered confirmatory set (Q4–5).
**AR:**
- (أ) التقسيم حسب السيناريو كاملًا، بنطاقات بذور منفصلة.
- (ب) الذكاء الاصطناعي يستلم كائن `Observation` فيه الخطة والقياسات فقط.
- (ج) اختبارات آلية تتأكد أن كود الذكاء الاصطناعي لا يصل للحقيقة، وأن تغيير الحقيقة بعد القياس لا يغيّر أي مُدخل.
- (د) لم تُستخدم بيانات الاختبار في اختيار النموذج أو معايرته.
- (هـ) التسرب على مستوى التصميم، الناتج عن إعادة استخدام مجموعة الاختبار الأولى، عالجناه بمجموعة التحقق التأكيدية المسجلة مسبقًا (السؤالان 4 و5).

### 12. Why train on synthetic data? / لماذا بيانات اصطناعية؟
**EN:** We need ground truth to know which deviations were missed, and real measurements alone cannot provide it. Synthetic data also allow controlled, fair comparisons. The cost is realism: our results describe our simulator, not a clinic.
**AR:** نحتاج الحقيقة الأرضية لنعرف أي الانحرافات فاتت، والقياس الحقيقي وحده لا يوفرها. كما تسمح المحاكاة بمقارنات عادلة ومضبوطة. الثمن هو الواقعية: نتائجنا تصف المحاكي، لا العيادة.

### 13. What is the clinical relevance? / ما الأهمية السريرية؟
**EN:** Detector spacing is a real limitation. In simulation, one measurement missed 17% of deviations and 46% of the smallest ones (σ 1.5–2.5 mm). A second, shifted measurement recovers much of that. Our AI did not improve on the standard shift. The clinical relevance of the method is not established.
**AR:** تباعد الكواشف قيد حقيقي. في المحاكاة فات القياس الواحد 17% من الانحرافات و46% من أصغرها (σ بين 1.5 و2.5 مم). القياس الثاني المُزاح يستعيد كثيرًا من ذلك. ذكاؤنا الاصطناعي لم يتفوق على الإزاحة القياسية، والأهمية السريرية للطريقة غير مثبتة.

### 14. What about false negatives? / ماذا عن السلبيات الكاذبة؟
**EN:** With AI guidance 9.4% of deviations were still missed (sensitivity 0.906), and even the oracle missed 5.3%. One extra measurement cannot see everything, so a low risk value is never presented as "safe".
**AR:** مع التوجيه فات 9.4% من الانحرافات (الحساسية 0.906)، وحتى الـOracle فاته 5.3%. قياس إضافي واحد لا يرى كل شيء، لذلك لا نعرض أي خطر منخفض على أنه "آمن".

### 15. And false positives? / والإيجابيات الكاذبة؟
**EN:** Error-free control scenarios (143 of them) produced a flag in at most 2.1% of cases for any strategy (AI: 1.4%). A second measurement adds readings, which slightly raises the chance of a noise flag.
**AR:** السيناريوهات الخالية من الأخطاء (143 سيناريو) أعطت إنذارًا في 2.1% منها كحد أقصى لأي استراتيجية (الذكاء الاصطناعي: 1.4%). القياس الثاني يضيف قراءات، فيرفع قليلًا احتمال إنذار سببه الضوضاء.

### 16. Does it generalise? / هل يعمم؟
**EN:** No, not reliably. On stripe-shaped deviations never seen in training, AI-guided reached 0.838 against 0.869 for the half-spacing shift (−0.031, p = 0.10).
**AR:** لا، ليس بشكل موثوق. على انحرافات شريطية لم يُدرَّب عليها حقق 0.838 مقابل 0.869 لإزاحة نصف المسافة (−0.031، p = 0.10).

### 17. Why not always use the half-spacing shift? / لماذا لا نستخدم إزاحة نصف المسافة دائمًا؟
**EN:** You should, based on our results. It is the recommended default, and our app says so.
**AR:** يجب ذلك بناءً على نتائجنا. هي الخيار الافتراضي الموصى به، والتطبيق يقول ذلك.

### 18. Is it safe for patients? / هل هو آمن للمرضى؟
**EN:** It is not used on patients. It is a simulation research prototype that controls no equipment and never replaces standard QA. A supplementary measurement does not guarantee patient safety.
**AR:** لا يُستخدم على المرضى. هو نموذج بحثي قائم على المحاكاة، لا يتحكم بأي جهاز، ولا يحل محل الـQA القياسي. والقياس الإضافي لا يضمن سلامة المريض.

### 19. What about regulation? / ماذا عن التنظيم؟
**EN:** In many jurisdictions, software that influences clinical QA decisions would likely need a quality-management system and regulatory assessment as medical-device software. We have no approval and make no clinical claims.
**AR:** أي برنامج يؤثر في قرارات الـQA السريرية سيحتاج على الأرجح، في كثير من الدول، نظام إدارة جودة وتقييمًا تنظيميًا بوصفه برنامج جهاز طبي. ليس لدينا أي موافقة، ولا ندّعي استخدامًا سريريًا.

### 20. Is it commercially feasible? / هل هو مجدٍ تجاريًا؟
**EN:** Not on the current evidence. Commercial value would require a real benefit over the half-shift, and we did not show one. We make no freedom-to-operate or patent claims. A related neural-reconstruction technology is already offered for licensing by a university.
**AR:** ليس بالأدلة الحالية. القيمة التجارية تتطلب فائدة حقيقية فوق إزاحة نصف المسافة، ولم نُظهر ذلك. لا ندّعي حرية التشغيل ولا براءة اختراع، وتقنية قريبة لإعادة البناء بالشبكات العصبية معروضة للترخيص من جامعة.

### 21. Why gradient boosting? / لماذا الأشجار المعززة؟
**EN:** The data are tabular features with about 10⁶ points. Gradient-boosted trees are accurate, fast on a CPU and easy to inspect. A logistic-regression baseline was much worse (validation AP 0.005 vs 0.148). Point-level AUC was 0.93, but **a good point-level model did not produce better shift decisions**.
**AR:** البيانات جدولية بنحو مليون نقطة. الأشجار المعززة دقيقة وسريعة على المعالج المركزي وسهلة الفحص. الانحدار اللوجستي كان أسوأ بكثير (AP على بيانات التحقق 0.005 مقابل 0.148). بلغ AUC على مستوى النقطة 0.93، لكن **جودة النموذج على مستوى النقطة لم تُنتج قرارات إزاحة أفضل**.

### 22. Did you change anything after seeing results? / هل غيّرتم شيئًا بعد رؤية النتائج؟
**EN:** Yes, and we disclose it. In the first full run, the AI re-measured errors that were already flagged, and the noise was too high, causing about 40% false alarms. We fixed both after seeing that test set. This made the set non-independent, which is why the confirmatory evaluation exists. Run 1 and the original v2 outputs are archived.
**AR:** نعم، ونعلن ذلك. في التشغيل الكامل الأول كان الذكاء الاصطناعي يعيد قياس أخطاء مكتشفة أصلًا، وكانت الضوضاء عالية فسببت نحو 40% إنذارات كاذبة. أصلحنا الأمرين بعد رؤية مجموعة الاختبار تلك، فصارت غير مستقلة، ولهذا أُضيف التقييم التأكيدي. النسخة الأولى ومخرجات النسخة الثانية الأصلية محفوظة.

### 23. Why a 3% dose-difference threshold and not gamma? / لماذا 3% وليس غاما؟
**EN:** For transparency, and because a pure dose-difference rule isolates the sampling effect. Gamma analysis is future work.
**AR:** للشفافية، ولأن قاعدة فرق الجرعة البسيطة تعزل أثر أخذ العينات. تحليل غاما ضمن العمل المستقبلي.

### 24. How realistic are the detector settings? / ما مدى واقعية إعدادات الكواشف؟
**EN:** They are illustrative values in the general range of commercial arrays: 5–10 mm spacing, 0.8–5 mm detectors and 0.3–1% noise. They are not product specifications, and response effects are not modelled.
**AR:** قيم توضيحية ضمن النطاق العام للمصفوفات التجارية: تباعد 5–10 مم، وكواشف 0.8–5 مم، وضوضاء 0.3–1%. ليست مواصفات منتج معيّن، ولم نُنمذج تأثيرات استجابة الكاشف.

### 25. Can I reproduce your results? / هل يمكن إعادة إنتاج النتائج؟
**EN:** Yes. Run `pip install -r requirements.txt`, then `python -m experiments.train_model` and `python -m experiments.run_experiments`. All seeds are fixed. Re-running reproduced the earlier sensitivity estimates exactly, and all 45 automated tests pass.
**AR:** نعم: `pip install -r requirements.txt` ثم `python -m experiments.train_model` ثم `python -m experiments.run_experiments`. كل البذور العشوائية ثابتة. إعادة التشغيل أنتجت تقديرات الحساسية السابقة نفسها تمامًا، ونجحت جميع الاختبارات الآلية الـ45.

### 26. Did you use AI to build this? / هل استخدمتم الذكاء الاصطناعي في البناء؟
**EN:** Yes. Development was assisted by an AI coding assistant (Claude), and we disclose this. All results come from the included code and tests.
**AR:** نعم، بمساعدة مساعد برمجة ذكي (Claude)، ونفصح عن ذلك. كل النتائج صادرة من الكود والاختبارات المرفقة.

### 27. What would convince you the method works? / ما الذي يثبت أن الطريقة تعمل؟
**EN:** First, a pre-registered simulation result showing a significant gain over the half-spacing shift, which we do not have. Then a phantom study with a real array and known, deliberately introduced errors under equal time budgets.
**AR:** أولًا نتيجة محاكاة مسجلة مسبقًا تُظهر تفوقًا دالًا على إزاحة نصف المسافة، وهذا ما لا نملكه حاليًا. ثم تجربة على فانتوم بمصفوفة حقيقية وأخطاء معروفة مُدخلة عمدًا، بالميزانية الزمنية نفسها.
