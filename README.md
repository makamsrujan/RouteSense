# RouteSense — QUASAR Level 0

**Educational simulation. All 120 deliveries are synthetic. No real-world deliveries or rider logs were used.**

## Run

Python 3.9+; standard library only.

```bash
python src/pipeline.py
python -m unittest discover -s tests -v
```

The pipeline deterministically recreates all CSVs and reports (seed `20261231`). Do not edit `data/original` after generation; clean transformations are written to `data/processed`.

## Task mapping

1. `data/original/deliveries_raw.csv`: 120 simulated deliveries, two Bengaluru area pairs, bicycle/scooter, four statuses, pickup-time estimates.
2. `data/original/estimates_raw.csv` and `events_raw.csv`: persistent delivery IDs, message IDs, times, units and updates. D-0042 has an updated ETA.
3. `reports/findings.md`: anomaly investigation, suspected duplicate and evidence needs.
4. `data/processed/deliveries_clean.csv` and `cleaning_decisions.csv`: immutable raw inputs, recorded actions, explicit unresolved cases.
5. `data/processed/accuracy_per_trip.csv` and `reports/metrics.json`: signed and absolute error, sample sizes, area and mode comparisons.
6. `reports/sensitivity_tests.json`: ETA perturbation, equivalent unit conversion, duplicate-message invariance.
7. `reports/findings.md` and `reports/video_script.md`: conclusions, limitations, reproduction instructions, 10–15 minute video outline.

## Interpretation

Signed error = actual delivery minutes − initial quoted minutes; positive means late. MAE = mean of absolute signed errors. Only structurally valid completed trips enter these metrics; cancelled, unfinished and unresolved remain in the source data. Revised ETA messages are not counted as separate deliveries.

## Data provenance and limits

All observations, locations, durations, delays, and events are simulated. Injected anomalies are deliberate examples. The analysis tests code behavior, not real-world delivery prediction accuracy. The records have no independent rider evidence; the label `verified_structure_only` means the timestamp is internally consistent, not externally verified.

## Submission

Upload this repository to GitHub, record a **personal camera-facing 10–15 minute video**, and upload the technical document and video using the official QUASAR form. The repository URL and submission confirmations must be supplied by the participant. Do not mark tasks complete before checking deliverables.
