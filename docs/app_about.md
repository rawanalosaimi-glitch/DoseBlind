### Mission
Help medical physicists use an extra QA measurement where it is most informative — **detect the unseen, measure with confidence** — while being honest about what a sparse measurement cannot show.

### Intended users
Medical physicists and QA researchers investigating detector-array sampling strategies. Educational use for medical-physics students is a side benefit, not the purpose.

### Intended future clinical workflow (concept, not implemented clinically)
1. Physicist performs the routine array measurement.
2. DoseBlind AI analyses plan, geometry and residuals, and shows a risk map with its uncertainty.
3. If evidence is sufficient, it recommends one whole-array translation; otherwise it says the evidence is inconclusive.
4. The physicist decides whether to perform the supplementary measurement, under existing QA procedures.
5. Only **measured** flags count as findings.

### Development status
Simulation-based research prototype (Technology Readiness: proof of concept in simulation). Trained and evaluated on synthetic data only. Not tested with real detectors or patient plans.

### Ethical and safety considerations
* Not a medical device; not clinically validated; must not influence patient treatment.
* Never replaces existing QA procedures or professional judgement.
* A low predicted risk is **not** a guarantee of absence of errors; a supplementary measurement does **not** guarantee patient safety.
* No patient data were used. Ground truth is isolated from the AI in code and verified by automated tests.
* Does not control or communicate with any treatment or QA equipment.
* AI-assisted development: the code, documentation and media were produced with the help of an AI assistant (Claude) and reviewed through automated tests; third-party libraries are listed in `THIRD_PARTY_LICENSES.md`.

### Hackathon presentation summary
DoseBlind AI is a reproducible simulation study plus interactive app. It trains a calibrated tree-ensemble to estimate where a missed dose deviation may remain after an array measurement, recommends one rigid array translation, and benchmarks this against single, random, fixed half-spacing and non-AI heuristic strategies under an equal measurement budget, reporting confidence intervals, a stress test and negative findings openly.
