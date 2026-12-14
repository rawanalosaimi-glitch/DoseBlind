# Judges' Questions & Answers / أسئلة الحكام وإجاباتها

All numbers come from `results/summary_metrics.json` (synthetic held-out test, 600 scenarios, 878 deviations, unless stated).
جميع الأرقام من ملف النتائج (اختبار مستقل اصطناعي: 600 سيناريو، 878 انحرافًا ما لم يُذكر غير ذلك).

---

### 1. Is this novel? / هل الفكرة جديدة؟
**EN:** We do not claim it is the first. Shifted-and-merged array measurements with a fixed half-spacing shift exist, and AI has been used to predict QA outcomes and to super-resolve sparse array data. In our limited search we did not find a learned, per-measurement choice of a whole-array translation. Because we could not search full-text and patent databases, we present it as a reproducible research investigation, not a novelty claim.
**AR:** لا ندّعي أننا الأوائل. الإزاحة الثابتة بنصف المسافة موجودة، والذكاء الاصطناعي استُخدم للتنبؤ بنتائج الـQA ولإعادة بناء الجرعة. في بحثنا المحدود لم نجد اختيارًا متعلَّمًا لإزاحة المصفوفة لكل قياس، لكن لأن البحث لم يشمل قواعد البيانات الكاملة وبراءات الاختراع نقدمه كبحث قابل لإعادة الإنتاج وليس ادعاء أسبقية.

### 2. What existing research is closest? / ما أقرب الأبحاث الموجودة؟
**EN:** Studies that merge a second array acquisition shifted by half a spacing (seven29/OCTAVIUS, MapCHECK 2, MatriXX), ML "virtual QA" that predicts gamma passing rates, and 2025–2026 conference abstracts on neural super-resolution from sparse arrays. See `docs/Novelty_and_Prior_Art_Matrix.md`.
**AR:** دراسات دمج قياس ثانٍ مُزاح بنصف المسافة، ونماذج "QA افتراضي" تتنبأ بنسبة نجاح غاما، وملخصات مؤتمرات 2025–2026 عن رفع الدقة بالشبكات العصبية من مصفوفات متفرقة.

### 3. Why do you need AI? Isn't the half-spacing shift enough? / لماذا الذكاء الاصطناعي؟ أليست إزاحة نصف المسافة كافية؟
**EN:** The half-spacing shift is a strong baseline and we compare against it directly. AI can add value only when the first measurement contains clues about where a missed deviation is, such as small sub-threshold residuals. Our result was +0.008 sensitivity (0.908 vs 0.900), which was not significant (p = 0.28). So the honest answer is: AI is at least comparable, gives an uncertainty signal, and clearly beats random shifts, but a significant advantage is not yet proven.
**AR:** إزاحة نصف المسافة خط أساس قوي وقارنّا بها مباشرة. الذكاء الاصطناعي يضيف قيمة فقط عندما يحمل القياس الأول دلائل على مكان الخطأ الفائت. النتيجة +0.008 (0.908 مقابل 0.900) وغير دالة إحصائيًا. الجواب الصادق: مقارب على الأقل، ويعطي إشارة عدم يقين، ويتفوق بوضوح على العشوائي، لكن التفوق لم يُثبت بعد.

### 4. Is it really machine learning or just rules? / هل هو تعلم آلة فعلًا أم قواعد ثابتة؟
**EN:** The risk model is a trained ensemble of 5 gradient-boosted tree classifiers fitted on 1.2 million labelled points from 800 scenarios, with model selection and isotonic calibration on separate validation data. The shift optimiser is a transparent rule, and we test it with hand-crafted (non-learned) weights as an ablation.
**AR:** نموذج الخطر مُدرَّب: 5 نماذج أشجار معززة على 1.2 مليون نقطة من 800 سيناريو، مع اختيار النموذج والمعايرة على بيانات تحقق منفصلة. أما خوارزمية اختيار الإزاحة فقاعدة شفافة، واختبرناها بأوزان يدوية غير متعلمة للمقارنة.

### 5. How did you prevent data leakage? / كيف منعتم تسرب البيانات؟
**EN:** (a) Splits are by whole scenario with disjoint seed ranges. (b) The AI receives an `Observation` object that contains only the plan and the measurements. (c) Automated tests check that the `ai/` code never references ground truth, and that changing the hidden truth after measuring does not change any AI input. (d) The test set was not used for model selection or calibration.
**AR:** (أ) التقسيم حسب السيناريو كاملًا. (ب) الذكاء الاصطناعي يستلم الخطة والقياسات فقط. (ج) اختبارات آلية تتأكد أن كود الذكاء الاصطناعي لا يصل للحقيقة، وأن تغيير الحقيقة لا يغير المدخلات. (د) لم نستخدم بيانات الاختبار لاختيار النموذج أو معايرته.

### 6. Why train on synthetic data? / لماذا بيانات اصطناعية؟
**EN:** Ground truth is needed to know which deviations were missed, and that is impossible with real measurements alone. Synthetic data also allow controlled, fair comparisons. The cost is realism: probabilities reflect our synthetic error model and may not transfer to clinic.
**AR:** نحتاج الحقيقة لنعرف أي الأخطاء فاتت، وهذا مستحيل بالقياس الحقيقي وحده، كما تسمح المحاكاة بمقارنات عادلة. الثمن هو الواقعية: الاحتمالات تعكس نموذجنا الاصطناعي وقد لا تنتقل للعيادة.

### 7. What is the clinical relevance? / ما الأهمية السريرية؟
**EN:** Detector spacing is a real limitation and planar QA can miss errors. In simulation, one measurement missed about 19% of deviations, and about 53% of the smallest ones. Clinical relevance of our method is not yet established; it requires phantom and clinical validation.
**AR:** تباعد الكواشف قيد حقيقي. في المحاكاة فات القياس الواحد نحو 19% من الانحرافات و53% من الأصغر حجمًا. الأهمية السريرية لطريقتنا غير مثبتة بعد وتحتاج تحققًا على فانتوم وبيانات سريرية.

### 8. What about false negatives? / ماذا عن السلبيات الكاذبة؟
**EN:** Even with AI guidance, 9.2% of test deviations were still missed (sensitivity 0.908), and the oracle still missed 6.7%. One extra measurement cannot see everything. That is why a low risk value is never presented as "safe".
**AR:** حتى مع التوجيه فات 9.2% من الانحرافات، وحتى الـOracle فاته 6.7%. قياس إضافي واحد لا يرى كل شيء، لذلك لا نعرض أي خطر منخفض على أنه "آمن".

### 9. And false positives? / والإيجابيات الكاذبة؟
**EN:** Flag precision was about 0.999, and error-free control scenarios produced a flag in at most 2% of cases for any strategy on the test set (AI: 0.020). Adding a second measurement adds readings, so it slightly increases the chance of a noise flag.
**AR:** دقة الإنذارات نحو 0.999، والسيناريوهات الخالية من الأخطاء أعطت إنذارًا في 2% كحد أقصى. القياس الثاني يزيد عدد القراءات فيرفع قليلًا احتمال إنذار بسبب الضوضاء.

### 10. Does it generalise? / هل يعمم؟
**EN:** Only partly. On stripe-shaped deviations never seen in training, AI-guided reached 0.883 vs 0.895 for the half-spacing shift (not significant). This is a known limitation, and training with realistic MLC-type errors is our next step.
**AR:** جزئيًا فقط. على أخطاء شريطية لم يُدرَّب عليها حقق 0.883 مقابل 0.895 لإزاحة نصف المسافة. هذا قيد معروف، والخطوة التالية تدريب على أخطاء واقعية من نوع MLC.

### 11. What does the extra measurement cost? / ما تكلفة القياس الإضافي؟
**EN:** One extra delivery and array repositioning, the same cost as the established shifted-measurement practice. All two-measurement strategies were compared with exactly the same budget. Selection takes about 0.15 s on a laptop CPU. Measured benefit: 13.8 extra detected deviations per 100 supplementary measurements for AI, vs 12.7 for the half-shift.
**AR:** تسليم إضافي وإعادة وضع المصفوفة، أي نفس تكلفة الطريقة المعروفة. كل الاستراتيجيات لها نفس الميزانية. الاختيار يستغرق نحو 0.15 ثانية. الفائدة: 13.8 انحرافًا إضافيًا لكل 100 قياس إضافي مقابل 12.7 لإزاحة نصف المسافة.

### 12. Why not always use the half-spacing shift? / لماذا لا نستخدم إزاحة نصف المسافة دائمًا؟
**EN:** That is a perfectly reasonable choice, and our results support it as a strong default. DoseBlind AI aims to add case-specific targeting and an explicit statement when there is no evidence to do better. In "low evidence" cases its choice is essentially geometric.
**AR:** خيار معقول تمامًا ونتائجنا تدعمه كخيار افتراضي قوي. هدفنا إضافة استهداف حسب الحالة، والتصريح عندما لا يوجد دليل يسمح بأفضل من ذلك.

### 13. Is it safe for patients? / هل هو آمن للمرضى؟
**EN:** It is not used on patients. It is a simulation research prototype, does not control any equipment, and only adds information. It never replaces standard QA. A supplementary measurement does not guarantee patient safety.
**AR:** لا يُستخدم على المرضى. نموذج بحثي بالمحاكاة، لا يتحكم بأي جهاز، ولا يحل محل الـQA القياسي. القياس الإضافي لا يضمن سلامة المريض.

### 14. What about regulation? / ماذا عن التنظيم؟
**EN:** Software that influences clinical QA decisions would likely need quality-management processes and regulatory assessment as medical-device software in many jurisdictions. We have no approval and make no clinical claims. Validation steps come first.
**AR:** أي برنامج يؤثر في قرارات الـQA السريرية سيحتاج على الأرجح نظام جودة وتقييمًا تنظيميًا كبرنامج جهاز طبي. ليس لدينا موافقة ولا ندّعي استخدامًا سريريًا.

### 15. Is it commercially feasible? / هل هو مجدٍ تجاريًا؟
**EN:** Possibly as a software add-on to existing QA platforms, since the hardware action (shifting the array) already exists. But commercial value depends on proving a real benefit over the half-shift, which we have not done. We make no freedom-to-operate or patent claims.
**AR:** ربما كإضافة برمجية لمنصات الـQA الحالية لأن عملية إزاحة المصفوفة موجودة أصلًا. لكن القيمة التجارية تعتمد على إثبات فائدة حقيقية فوق إزاحة نصف المسافة، وهذا لم يحدث بعد.

### 16. Why gradient boosting and not deep learning or Gaussian processes? / لماذا الأشجار المعززة؟
**EN:** The data are tabular features with about 10⁶ points. Gradient-boosted trees are accurate, fast on a CPU and easy to inspect. A Gaussian process scales poorly at this size, and deep learning is not justified here. A logistic-regression baseline performed much worse (validation AP 0.005 vs 0.148).
**AR:** البيانات جدولية بحوالي مليون نقطة. الأشجار المعززة دقيقة وسريعة وقابلة للفحص. العمليات الغاوسية بطيئة بهذا الحجم، والتعلم العميق غير مبرر هنا. الانحدار اللوجستي كان أسوأ بكثير.

### 17. Are the probabilities trustworthy? / هل الاحتمالات موثوقة؟
**EN:** They are calibrated on held-out validation data and reasonably reliable on the test set (Brier 0.0026). They describe our synthetic world only, and the model rarely predicts above 0.7. Ensemble spread underestimates total uncertainty.
**AR:** معايرة على بيانات تحقق منفصلة ومقبولة على الاختبار، لكنها تصف عالمنا الاصطناعي فقط، ونادرًا ما تتجاوز 0.7.

### 18. Did you change anything after seeing results? / هل غيّرتم شيئًا بعد رؤية النتائج؟
**EN:** Yes, and we disclose it. The first full run used a label that made the AI re-measure already-flagged errors (worse than the half-shift), and its noise level caused about 40% false alarms. We corrected both design flaws and archived run 1 in `results/archive_v1/`. This is a limitation: the final test data come from the same simulator.
**AR:** نعم ونعلن ذلك. النسخة الأولى كانت توجه القياس لأخطاء مكتشفة (أسوأ من نصف المسافة) وبضوضاء عالية سببت 40% إنذارات كاذبة. صححنا الخللين وحفظنا النسخة الأولى للشفافية.

### 19. Why a 3% dose-difference threshold and not gamma? / لماذا 3% وليس غاما؟
**EN:** For transparency and simplicity in 2-D. A pure dose-difference rule isolates the sampling effect we study. Gamma analysis is listed as future work.
**AR:** للبساطة والشفافية، ولعزل أثر أخذ العينات الذي ندرسه. تحليل غاما ضمن العمل المستقبلي.

### 20. How realistic are the detector settings? / ما مدى واقعية إعدادات الكواشف؟
**EN:** We used illustrative values in the general range of commercial arrays (5–10 mm spacing, 0.8–5 mm detectors, 0.3–1% noise). They are not specifications of any product, and response effects such as energy dependence and cross-talk are not modelled.
**AR:** قيم توضيحية ضمن النطاق العام للمصفوفات التجارية، وليست مواصفات منتج معين، ولم نُنمذج تأثيرات مثل الاعتماد على الطاقة.

### 21. Can I reproduce your results? / هل يمكن إعادة إنتاج النتائج؟
**EN:** Yes: `pip install -r requirements.txt`, then `python -m experiments.train_model` and `python -m experiments.run_experiments`. All seeds are fixed. A clean virtual-environment install passed all 43 tests.
**AR:** نعم بأوامر محددة وبذور عشوائية ثابتة، وتثبيت نظيف اجتاز 43 اختبارًا.

### 22. Did you use AI to build this? / هل استخدمتم الذكاء الاصطناعي في البناء؟
**EN:** Yes. Development was assisted by an AI coding assistant (Claude), and we disclose this. All results come from the included code and tests, and I can explain each component.
**AR:** نعم، بمساعدة مساعد برمجة ذكي (Claude) ونفصح عن ذلك. كل النتائج من الكود والاختبارات المرفقة، وأستطيع شرح كل جزء.

### 23. What would convince you the method works? / ما الذي يثبت أن الطريقة تعمل؟
**EN:** A phantom study with a real array and known, deliberately introduced errors, showing a statistically significant gain over the half-spacing shift under equal time budgets.
**AR:** تجربة فانتوم بمصفوفة حقيقية وأخطاء معروفة تُظهر تفوقًا دالًا إحصائيًا على إزاحة نصف المسافة بنفس الوقت.
