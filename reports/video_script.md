# RouteSense L0 — 10–15 minute personal video outline

**Speak on camera and share your screen; do not claim synthetic data was collected in the field.**

- 0:00–1:00: Introduce RouteSense, scope, simulated data and limitations.
- 1:00–2:30: Show raw dataset, two areas, 120 trips, statuses, pickup-time features.
- 2:30–4:00: Follow D-0042, show pickup, first ETA, rider update and revised ETA; explain delivery vs message IDs.
- 4:00–5:30: Show D-0009 negative duration, D-0031 extreme duration, exact duplicate ETA, and possible explanations.
- 5:30–7:00: Demonstrate cleaning_decisions.csv, quarantined and retained flagged cases, unchanged originals.
- 7:00–9:00: Explain signed error, absolute error, group comparisons, sample sizes and exclusions using metrics.json.
- 9:00–11:30: Open sensitivity_tests.json; demonstrate changed ETA, seconds conversion and duplicate-message test.
- 11:30–13:30: Recommendations, uncertainty, synthetic-only limitations and next real-data steps.
- 13:30–14:30: Run `python src/pipeline.py` and tests; show how another student can reproduce results.
