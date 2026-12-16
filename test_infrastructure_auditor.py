"""Synthetic tests for the CSV-mode unknown-metric rule.

No credentials and no network access are used.
"""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from infrastructure_auditor import InfrastructureAuditor

ROOT = Path(__file__).resolve().parent


class UnknownMetricTests(unittest.TestCase):
  def setUp(self):
    self._tempdir = tempfile.TemporaryDirectory()
    self._previous_cwd = os.getcwd()
    os.chdir(self._tempdir.name)
    self.auditor = InfrastructureAuditor()

  def tearDown(self):
    os.chdir(self._previous_cwd)
    self._tempdir.cleanup()

  def run_rows(self, rows):
    return self.auditor.run_pipeline(pd.DataFrame(rows))

  def test_bundled_sample_still_135_50_complete(self):
    results = self.auditor.run_pipeline(
        pd.read_csv(ROOT / "sample_aws_data.csv")
    )
    self.assertEqual(results["total_waste"], 135.50)
    self.assertEqual(results["scan_status"], "complete")
    self.assertEqual(results["unknown_metric_count"], 0)
    self.assertEqual(results["unknown_metrics"], [])

  def test_blank_cpu_excluded_and_partial(self):
    results = self.run_rows([
        {
            "resource_id": "i-synthetic-blank",
            "amount": 100.0,
            "cpu_utilization": "",
            "unattached_storage_cost": 0.0,
        }
    ])
    self.assertEqual(results["total_waste"], 0.0)
    self.assertEqual(results["annualized_waste"], 0.0)
    self.assertEqual(results["scan_status"], "partial")
    self.assertEqual(results["unknown_metric_count"], 1)
    self.assertEqual(len(results["unknown_metrics"]), 1)
    self.assertNotIn("i-synthetic-blank", results["unknown_metrics"])
    self.assertEqual(len(results["unknown_metrics"][0]), 16)

    with open("audit_report.json", encoding="utf-8") as f:
      self.assertEqual(json.load(f), results)
    markdown = Path("executive_summary.md").read_text(encoding="utf-8")
    self.assertIn("**Scan Status:** partial", markdown)
    self.assertIn("**Unknown Metric Count:** 1", markdown)
    self.assertIn(results["unknown_metrics"][0], markdown)
    self.assertNotIn("i-synthetic-blank", markdown)

  def test_non_numeric_cpu_excluded(self):
    results = self.run_rows([
        {
            "resource_id": "i-synthetic-non-numeric",
            "amount": 100.0,
            "cpu_utilization": "not-a-number",
            "unattached_storage_cost": 0.0,
        }
    ])
    self.assertEqual(results["total_waste"], 0.0)
    self.assertEqual(results["scan_status"], "partial")
    self.assertEqual(results["unknown_metric_count"], 1)

  def test_no_cpu_column_partial(self):
    results = self.run_rows([
        {
            "resource_id": "i-synthetic-no-cpu-column",
            "amount": 100.0,
            "unattached_storage_cost": 0.0,
        }
    ])
    self.assertEqual(results["total_waste"], 0.0)
    self.assertEqual(results["scan_status"], "partial")
    self.assertEqual(results["unknown_metric_count"], 1)
    self.assertEqual(len(results["unknown_metrics"]), 1)

  def test_storage_blank_cpu_counted_once(self):
    results = self.run_rows([
        {
            "resource_id": "vol-synthetic-storage",
            "amount": 15.50,
            "cpu_utilization": "",
            "unattached_storage_cost": 15.50,
        }
    ])
    self.assertEqual(results["total_waste"], 15.50)
    self.assertEqual(results["scan_status"], "complete")
    self.assertEqual(results["unknown_metric_count"], 0)
    self.assertEqual(results["unknown_metrics"], [])

  def test_known_idle_unchanged_and_cpu_at_least_five_not_waste(self):
    results = self.run_rows([
        {
            "resource_id": "i-synthetic-idle",
            "amount": 120.0,
            "cpu_utilization": 2.1,
            "unattached_storage_cost": 0.0,
        },
        {
            "resource_id": "i-synthetic-at-threshold",
            "amount": 50.0,
            "cpu_utilization": 5.0,
            "unattached_storage_cost": 0.0,
        },
        {
            "resource_id": "i-synthetic-busy",
            "amount": 45.0,
            "cpu_utilization": 85.4,
            "unattached_storage_cost": 0.0,
        },
    ])
    self.assertEqual(results["total_waste"], 120.0)
    self.assertEqual(results["scan_status"], "complete")
    self.assertEqual(results["unknown_metric_count"], 0)

  def test_partial_cli_run_exits_zero_and_reports_unknown(self):
    csv_path = Path(self._tempdir.name) / "synthetic.csv"
    csv_path.write_text(
        "resource_id,amount,cpu_utilization,unattached_storage_cost\n"
        "i-synthetic-cli,100.0,,0.0\n",
        encoding="utf-8",
    )
    completed = subprocess.run(
        [
            sys.executable,
            str(ROOT / "infrastructure_auditor.py"),
            "--file",
            str(csv_path),
        ],
        cwd=self._tempdir.name,
        capture_output=True,
        text=True,
        check=False,
    )
    self.assertEqual(completed.returncode, 0, completed.stderr)
    self.assertIn("Scan Status:             partial", completed.stdout)
    self.assertIn("Unknown Metric Count:    1", completed.stdout)
    self.assertIn("Unknown Metrics:", completed.stdout)
    self.assertNotIn("i-synthetic-cli", completed.stdout)


if __name__ == "__main__":
  unittest.main()
