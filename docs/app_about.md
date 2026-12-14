### Mission
Make the limits of a QA measurement **visible and quantified before delivery**: detect the unseen, measure with confidence.

### Intended users
Medical physicists and QA researchers who plan detector-array measurements and want to know what a given measurement can
and cannot verify.

### Intended workflow (concept, not implemented clinically)
1. The physicist loads the plan and selects the array setup.
2. DoseBlind computes the Blind-Spot Certificate: the MDE95 per leaf row and jaw, and the blind spots.
3. It recommends 0, 1 or 2 supplementary shifted measurements to reach the department's target, and shows what remains blind.
4. The physicist decides, under existing QA procedures. Only measured flags count as findings.

### Development status
Simulation-based research prototype (proof of concept). Not tested with real detectors, linacs or patient plans.
Pre-registered results:
- the certificate's predictions were accurate;
- allocation saved about a quarter of supplementary deliveries compared with "always two";
- it was not better than the conventional single half-spacing shift (primary endpoint not met);
- it lost sensitivity for error shapes outside its library.

### Ethical and safety considerations
- Not a medical device, not clinically validated, and must not influence patient treatment.
- Never replaces or reduces mandatory QA procedures or professional judgement.
- A certificate with no blind spots is **not** a guarantee that no error exists. A supplementary measurement does not
  guarantee patient safety.
- No patient data. It does not control or communicate with any equipment.
- AI-assisted development: code, documents and media were produced with the help of an AI assistant (Claude) and checked by
  automated tests. Third-party libraries are listed in `THIRD_PARTY_LICENSES.md`.

### History
V1 (failed ML experiment) and V2 (pre-registered null result for AI-guided shift selection) are preserved. V3 changed the
question from "where should the AI measure?" to "what can this measurement not see, and how many measurements does this plan
need?".
