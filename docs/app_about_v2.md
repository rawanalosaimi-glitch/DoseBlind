### Mission
Investigate, openly and reproducibly, whether an extra QA measurement can be placed where it is most informative — **detect the unseen, measure with confidence** — while being honest about what a sparse measurement cannot show and about what our AI did not achieve.

### Intended users
Medical physicists and QA researchers investigating detector-array sampling strategies. Educational use for medical-physics students is a side benefit, not the purpose.

### Intended future clinical workflow (concept, not implemented clinically)
1. Physicist performs the routine array measurement.
2. DoseBlind AI analyses plan, geometry and residuals, and shows a risk map with its uncertainty.
3. If evidence is sufficient, it recommends one whole-array translation; otherwise it says the evidence is inconclusive.
4. The physicist decides whether to perform the supplementary measurement, under existing QA procedures.
5. Only **measured** flags count as findings.

### Development status
Simulation-based research prototype (Technology Readiness: proof of concept in simulation). Trained and evaluated on synthetic data only. Not tested with real detectors or patient plans. In the pre-registered confirmatory evaluation, AI-guided selection was **not better** than the standard fixed half-spacing shift, and the AI was inconclusive in about 98 % of scenarios. The half-spacing shift remains the recommended default.

### Ethical and safety considerations
* Not a medical device; not clinically validated; must not influence patient treatment.
* Never replaces existing QA procedures or professional judgement.
* A low predicted risk is **not** a guarantee of absence of errors; a supplementary measurement does **not** guarantee patient safety.
* No patient data were used. Ground truth is isolated from the AI in code and verified by automated tests.
* Does not control or communicate with any treatment or QA equipment.
* AI-assisted development: the code, documentation and media were produced with the help of an AI assistant (Claude) and reviewed through automated tests; third-party libraries are listed in `THIRD_PARTY_LICENSES.md`.

### Hackathon presentation summary
DoseBlind AI is a reproducible simulation study with an interactive app.
* It trains a calibrated tree ensemble to estimate where a missed dose deviation may remain after an array
  measurement, and recommends one rigid array translation.
* It benchmarks this against single, random, fixed half-spacing and non-AI heuristic strategies under an equal
  measurement budget.
* After a failed first version, it re-tested the frozen system on fresh, pre-registered data. The answer was a
  **null result**: no measurable gain over the standard half-spacing shift. That result, the failed first version
  and the stress test are reported openly.
