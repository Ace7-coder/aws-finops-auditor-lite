# AWS FinOps Auditor

Read-only AWS waste scan for one account. Runs on your machine with your credentials. No agent. It reports findings and does not change resources.

## Run the live scan

The live single-account package is on PyPI: [aws-finops-auditor](https://pypi.org/project/aws-finops-auditor/). Python 3.9 or newer.

```bash
pip install aws-finops-auditor
aws-finops-auditor --live
```

That scans the default region, `us-east-1`. For several regions in one run:

```bash
aws-finops-auditor --live --region us-east-1,us-east-2,us-west-2
```

For a live scan you need AWS credentials configured in your environment, with read-only access to EC2, RDS, CloudWatch, and the AWS Pricing API (`pricing:GetProducts`).

Checks EC2, EBS, Elastic IPs, NAT gateways, and RDS, plus public-exposure and encryption findings:

- **EC2:** running instances with low CPU utilization.
- **EBS:** available, unattached volumes.
- **Elastic IPs:** addresses with no association.
- **NAT gateways:** available gateways with under 1 MB of combined traffic over 7 days.
- **RDS:** older PostgreSQL and MySQL engine versions, flagged for review. Confirm extended-support eligibility and cost in AWS billing.
- **Anomalies:** public exposure and missing encryption, where the collected data shows them.

Output: terminal summary, `audit_report.json`, `executive_summary.md`. Cost figures are estimates for review, not your AWS bill. Check each finding before you delete anything.

**Version 1.3.0 (PyPI/Gumroad CLI) — unknown is never idle:** denied or missing CloudWatch data is reported as unknown, never as idle. Affected EC2 instances and NAT gateways are excluded from waste, findings, totals, and remediation scripts, counted in `unknown_metric_count` / `unknown_metrics`, and the scan is flagged `scan_status: partial`. A partial scan still exits with code 0, so check `scan_status` if you automate around it. Finding counts and totals may be lower than in 1.2.4 where missing metrics were previously read as zero.

Synthetic sample and exact IAM: [aceengineeringsoftware.com/finops.html](https://aceengineeringsoftware.com/finops.html) — synthetic sample PDF/CSV/JSON plus `scan_coverage.json` (the Marketplace four-check, report-only output shape with EBS snapshot status enrichment, not a customer account; CLI/Lite editions include neither enrichment nor coverage) and the exact IAM policies and network behavior.

## What this repo is

This repo is a partial public mirror. It holds the CSV-mode script and sample data only. The bundled script does not scan a live AWS account, and it does not run the NAT gateway or RDS checks. The live single-account package is on [PyPI](https://pypi.org/project/aws-finops-auditor/). Multi-account scanning and license-gated features are paid.

| Capability | This repo | PyPI package (free) |
| :--- | :---: | :---: |
| Live AWS scan | No | Yes, one account |
| CSV analysis | Yes | Yes |
| EC2, EBS, and Elastic IP checks | No, CSV rows only | Yes |
| NAT gateway and RDS checks | No | Yes |
| Public-exposure and encryption findings | From CSV columns | Yes |
| Terminal, JSON, and Markdown output | Yes | Yes |

### Run the CSV script in this repo

```bash
git clone https://github.com/Ace7-coder/aws-finops-auditor-lite.git
cd aws-finops-auditor-lite
pip install -r requirements.txt
python infrastructure_auditor.py --file sample_aws_data.csv
```

Sample data: [`sample_aws_data.csv`](sample_aws_data.csv). It is sample input, not a customer account.

In this CSV script, a non-storage row with a blank or non-numeric CPU value is unknown, not idle: it is excluded from waste and totals, counted in `unknown_metric_count` / `unknown_metrics`, and the run is flagged `scan_status: partial`.

## Paid version

Paid licenses are sold on Gumroad: https://aisser.gumroad.com/l/krgac

- **Practitioner, $149 one-time, key valid 366 days:** a license key for a single AWS account. It unlocks the license-gated features in the CLI: remediation script generation (`--remediate`), compliance evidence export (`--compliance`), and a CI waste threshold (`--fail-on-waste`). Review any generated remediation script yourself before running it.
- **Agency Pack, $999 one-time, key valid 366 days:** multi-account AWS Organizations scanning, executive PDF showback reports, and use on client infrastructure. Cross-account IAM roles must already exist in the member accounts (default role name `FinOpsAuditorAgencyReadOnly`; the scanner refuses the old `OrganizationAccountAccessRole` name). This is not zero setup.

Built by Ace Rodriguez, a Systems Engineer. Support is async by email: support@aceengineeringsoftware.com — https://aceengineeringsoftware.com/support.html

## License

The code and documentation in **this repository** — the CSV-mode script, sample data, and this README — are open source under the [MIT License](LICENSE) (Copyright (c) 2026 Ace Rodriguez).

That MIT license covers this repository only. The separate `aws-finops-auditor` package on PyPI and the paid Practitioner/Agency editions are proprietary software, not MIT-licensed and not open source; using the PyPI package or a paid edition does not grant MIT rights in it.
