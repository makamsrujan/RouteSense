# RouteSense L0 — Findings (SIMULATED DATA)

All delivery records and observations were generated for an educational scenario, not collected from actual riders. No real-world performance claims follow.

## Sample accounting
- Raw delivery rows: 120
- Completed: 103; analyzed: 102; quarantined due to negative duration: 1
- Unfinished: 8; cancelled: 6; unresolved: 3 (kept separately, not scored)
- Raw ETA messages: 124; exact duplicate removed in working copy: 1

## Overall pickup-ETA accuracy
- Mean signed error (actual minus quoted): 4.608 minutes. Positive means deliveries arrived later than quoted.
- Mean absolute error: 7.784 minutes.
- Sample size: 102 structurally usable completed trips.

## Group comparisons
{
  "Basavanagudi\u2013Jayanagar": {
    "n": 51,
    "mean_signed_error_minutes": 5.549,
    "mean_absolute_error_minutes": 8.529
  },
  "RVCE\u2013Kengeri": {
    "n": 51,
    "mean_signed_error_minutes": 3.667,
    "mean_absolute_error_minutes": 7.039
  }
}

{
  "bicycle": {
    "n": 33,
    "mean_signed_error_minutes": 4.939,
    "mean_absolute_error_minutes": 6.758
  },
  "scooter": {
    "n": 69,
    "mean_signed_error_minutes": 4.449,
    "mean_absolute_error_minutes": 8.275
  }
}

## Investigations
- D-0009: negative duration. Could be midnight date rollover, timezone or input error. No original external log exists; quarantine rather than guess.
- D-0031: unusually long duration. Keep and flag rather than discard a potentially informative delay.
- E-0042-02: revised ETA is a second message about D-0042, not a second delivery.
- Exact duplicate ETA: dropped only from working estimate table; original preserved.

## Recommendation and limitations
Keep pickup estimates and subsequent revisions separate. Monitor signed bias and absolute error by area/mode, and investigate late trips. Do not claim the estimates are validated on actual deliveries. Seek real, consented rider event logs and independent timestamp checks before operational deployment.

## Sensitivity tests
See sensitivity_tests.json for predictions, before/after results.
