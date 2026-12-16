# Changelog

## December 15, 2026

- CSV rows with blank or non-numeric CPU are now unknown, never idle.
  They are excluded from waste and totals, counted in
  `unknown_metric_count` / `unknown_metrics`, and the run is flagged
  `scan_status: partial`. The bundled synthetic sample is unchanged
  at $135.50, complete.
- README updated for CLI 1.3.0 on PyPI/Gumroad. This repository
  remains the MIT CSV-mode mirror only; it is not the live package.
