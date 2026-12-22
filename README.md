# Automated ITGC Testing Tool

![Status](https://img.shields.io/badge/Status-In%20Development-orange)
![Version](https://img.shields.io/badge/Prototype-v0.3-blue)
![Python](https://img.shields.io/badge/Python-3.14-blue)
![Tests](https://img.shields.io/badge/Tests-50%20Passed-brightgreen)
![License](https://img.shields.io/badge/License-MIT-green)

## Overview

The Automated ITGC Testing Tool is an independent software project exploring how automation can improve the efficiency, consistency, and reliability of IT General Controls (ITGC) testing.

The project focuses on structured evidence analysis, automated control testing, evidence validation, exception identification, and standardized reporting.

Future development will explore AI-assisted audit analysis.

## Current Release: Prototype v0.3

The current prototype includes four functional modules covering user access controls, termination timing analysis, and privileged access evidence validation.

### Module 1: Terminated User Access Testing

- Identifies terminated employees with active system accounts.
- Distinguishes between standard and administrator access.
- Assigns preliminary risk classifications.
- Generates a structured CSV exception report.

### Module 2: Privileged Access Testing

- Identifies active administrator accounts.
- Reconciles privileged accounts with employee records.
- Cross-references accounts against documented access approvals.
- Identifies missing, pending, or invalid approval evidence.
- Flags missing approver information and invalid approval dates.
- Generates a structured CSV exception report.

### Module 3: Termination Timing Testing

- Establishes the HR effective termination date as day zero.
- Measures delays between termination and IT notification.
- Measures delays between IT notification and access removal.
- Calculates post-termination exposure periods.
- Distinguishes completed access removal from ongoing exposure.
- Identifies late removals even when accounts are already disabled.
- Supports configurable control thresholds through JSON.
- Supports reproducible evidence snapshot dates.
- Generates detailed timing and exception reports.

### Module 4: Privileged Access Evidence Validation

- Reconciles privileged account listings against synthetic reference evidence.
- Detects accounts omitted from either population.
- Identifies mismatched usernames.
- Validates required evidence fields and reference metadata.
- Detects duplicate account records.
- Calculates population reconciliation coverage.
- Flags discrepancies requiring further investigation.
- Generates detailed reconciliation and discrepancy reports.

## Current Capabilities

- Automated CSV evidence ingestion
- Employee and system account reconciliation
- Terminated user access testing
- Privileged access authorization testing
- Termination notification and removal timing analysis
- Privileged account population reconciliation
- Configurable control thresholds
- Evidence snapshot date selection
- Basic evidence integrity validation
- Potential control exception identification
- Preliminary risk classification
- Automated CSV reporting
- Automated software testing

## Demonstration Results

All demonstration results use fictional and synthetic audit evidence.

Evidence snapshot date: December 14, 2026.

### Terminated User Access Testing

| Metric | Result |
|---|---:|
| Employee records processed | 10 |
| System accounts reviewed | 10 |
| Terminated user accounts | 4 |
| Disabled terminated accounts | 1 |
| Potential exceptions identified | 3 |
| High-risk exceptions | 1 |
| Medium-risk exceptions | 2 |

### Privileged Access Testing

| Metric | Result |
|---|---:|
| System accounts reviewed | 10 |
| Approval records processed | 2 |
| Active privileged accounts | 3 |
| Accounts passed | 1 |
| Potential exceptions identified | 2 |

These results require further investigation because the population validation module identified a potentially omitted account.

### Termination Timing Testing

| Metric | Result |
|---|---:|
| Terminated user accounts reviewed | 4 |
| Late IT notifications | 2 |
| Accounts with ongoing exposure | 3 |
| Completed removals exceeding thresholds | 1 |
| Accounts requiring review | 4 |
| Maximum observed exposure | 29 days |

#### Individual Timing Results

| Employee | Notification Delay | Removal Delay | Total Exposure | Status |
|---|---:|---:|---:|---|
| Michael Brown | 3 days | Open | 29 days | Ongoing |
| Daniel Taylor | 0 days | 4 days | 4 days | Completed |
| William Thomas | 1 day | Open | 13 days | Ongoing |
| Benjamin Jackson | 3 days | Open | 9 days | Ongoing |

### Privileged Access Evidence Validation

| Metric | Result |
|---|---:|
| Original privileged accounts | 3 |
| Reference privileged accounts | 4 |
| Successfully matched accounts | 3 |
| Population discrepancies | 1 |
| Reconciliation coverage | 75% |
| Validation status | Review required |

The demonstration identifies a synthetic service account, ACC011, that was intentionally omitted from the original privileged access population.

Reconciliation coverage measures successfully matched accounts divided by the reference population. It does not independently establish evidence completeness.

### Automated Software Testing

| Test Suite | Result |
|---|---:|
| Terminated User Testing | 7/7 |
| Privileged Access Testing | 10/10 |
| Termination Timing Testing | 16/16 |
| Privileged Access Evidence Validation | 17/17 |
| Total Tests Passed | 50/50 |
| Test Pass Rate | 100% |

Risk classifications and control thresholds are preliminary prototype rules and do not represent formal audit conclusions.

Exceptions across different modules may relate to the same system account.

## Configuration

Control testing thresholds are stored in:

`config/control_thresholds.json`

Default demonstration settings:

```json
{
    "terminated_user_access": {
        "max_notification_delay_days": 1,
        "max_access_removal_delay_days": 1,
        "max_total_exposure_days": 2
    }
}
```

These thresholds are configurable demonstration values, not universal ITGC or SOX requirements.

Timing calculations use calendar days.

For active accounts, ongoing exposure is measured through the selected evidence snapshot date.

## Features

| Feature | Status |
|---|---|
| Terminated User Access Testing | Implemented |
| Privileged Access Testing | Implemented |
| Termination Timing Analysis | Implemented |
| Privileged Population Reconciliation | Implemented |
| Configurable Control Thresholds | Implemented |
| CSV Evidence Ingestion | Implemented |
| Basic Evidence Validation | Implemented |
| CSV Exception Reporting | Implemented |
| Automated Software Testing | 50 tests passing |
| User Provisioning Testing | Planned |
| Periodic Access Review Testing | Planned |
| Segregation of Duties | Planned |
| Advanced Evidence Validation | Planned |
| Interactive Dashboard | Planned |
| Automated Excel Reporting | Planned |
| AI-Assisted Audit Analysis | Planned |

## Technology Stack

| Technology | Purpose | Status |
|---|---|---|
| Python | Core application logic | Active |
| Pandas | Data processing and analysis | Active |
| Pytest | Automated software testing | Active |
| JSON | Configurable control requirements | Active |
| Git | Version control | Active |
| Streamlit | Interactive dashboard | Planned |
| OpenPyXL | Excel report generation | Planned |
| GitHub Actions | Continuous integration | Planned |

## Project Structure

```text
automated-itgc-testing/
|-- config/
|   `-- control_thresholds.json
|-- data/
|   |-- employees.csv
|   |-- user_access.csv
|   |-- access_approvals.csv
|   |-- access_removals.csv
|   |-- termination_notifications.csv
|   `-- privileged_access_reference.csv
|-- reports/
|   |-- terminated_user_exceptions.csv
|   |-- privileged_access_exceptions.csv
|   |-- termination_timing_results.csv
|   |-- termination_timing_exceptions.csv
|   |-- privileged_population_results.csv
|   `-- privileged_population_discrepancies.csv
|-- src/
|   |-- terminated_user_testing.py
|   |-- privileged_access_testing.py
|   |-- termination_timing_testing.py
|   `-- privileged_access_validation.py
|-- tests/
|   |-- test_terminated_users.py
|   |-- test_privileged_access.py
|   |-- test_termination_timing.py
|   `-- test_privileged_access_validation.py
|-- requirements.txt
|-- requirements-dev.txt
|-- .gitignore
|-- LICENSE
`-- README.md
```

## Getting Started

### Clone the Repository

```bash
git clone https://github.com/samwagdev/automated-itgc-testing.git
cd automated-itgc-testing
```

### Create a Virtual Environment

```powershell
python -m venv .venv
```

### Install Dependencies

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
```

### Run Terminated User Access Testing

```powershell
.\.venv\Scripts\python.exe src\terminated_user_testing.py
```

### Run Termination Timing Testing

```powershell
.\.venv\Scripts\python.exe src\termination_timing_testing.py --as-of 2026-12-14
```

### Run Privileged Access Evidence Validation

```powershell
.\.venv\Scripts\python.exe src\privileged_access_validation.py --as-of 2026-12-14
```

Resolve population discrepancies before relying on the privileged access testing results.

### Run Privileged Access Testing

```powershell
.\.venv\Scripts\python.exe src\privileged_access_testing.py
```

### Run All Automated Tests

```powershell
.\.venv\Scripts\python.exe -m pytest tests -v
```

Generated reports are saved in the `reports/` directory.

## Development Roadmap

- [x] Repository initialization
- [x] Development environment configuration
- [x] Synthetic audit dataset generation
- [x] Terminated user testing prototype
- [x] Privileged access testing prototype
- [x] Termination timing analysis
- [x] Configurable control thresholds
- [x] Privileged population reconciliation
- [x] CSV exception report generation
- [x] Automated test suites for all four modules
- [x] Dependency documentation
- [ ] Additional control testing modules
- [ ] Advanced evidence validation
- [ ] Integrated control testing workflow
- [ ] Automated Excel reporting
- [ ] Interactive dashboard
- [ ] AI integration
- [ ] Continuous integration
- [ ] Version 1.0 release

## Development Log

### December 22, 2026 - Prototype v0.3

- Added termination notification and access removal evidence.
- Implemented termination timing analysis.
- Established separate notification and removal delay calculations.
- Introduced configurable control thresholds.
- Implemented reproducible evidence snapshot dates.
- Added privileged account population reconciliation.
- Identified an intentionally omitted synthetic service account.
- Generated four additional CSV reports.
- Added 33 automated software tests.
- Successfully passed all 50 automated tests.
- Incorporated feedback from the professional audit community.

### December 20, 2026 - Prototype v0.2

- Created a synthetic access approval dataset.
- Implemented privileged access authorization testing.
- Identified two deliberately introduced privileged access exceptions.
- Added approval evidence validation.
- Generated a dedicated privileged access exception report.
- Developed 10 additional automated software tests.
- Successfully passed all 17 automated tests.

### December 14, 2026 - Prototype v0.1

- Established the Python development environment.
- Created synthetic employee and system access datasets.
- Implemented terminated user access testing.
- Successfully identified three deliberately introduced exceptions.
- Implemented preliminary risk classification.
- Generated a structured CSV exception report.
- Developed and passed seven automated software tests.
- Documented application dependencies.

## Current Limitations

- Testing is limited to structured synthetic CSV evidence.
- Privileged access testing focuses on active administrator accounts.
- Approval timing and approver authority are not yet validated.
- The timing module assumes one notification and removal record where applicable.
- Historical account status changes are not reconstructed.
- Population reconciliation is currently scoped to Active Directory.
- Reference evidence source authenticity is not independently verified.
- The original and reference populations are assumed to represent the same snapshot date.
- Evidence validation does not automatically block the privileged access testing module.
- Risk classifications and thresholds are preliminary.
- The current prototype is rule-based and does not use artificial intelligence.

## Security and Data Privacy

This project uses exclusively synthetic and fictional audit data.

No confidential company information, proprietary audit methodologies, internal control documentation, or real employee records are included.

## Disclaimer

This is an independent educational and professional development project. It is not affiliated with or endorsed by any employer.

The tool supports exploratory audit analysis and does not replace professional auditor judgment or formal control testing requirements.

The current prototype is not production-ready.

## Author

**Samuel Wagner**

IT Audit | Cybersecurity | AI Engineering | Software Development

- GitHub: https://github.com/samwagdev
- LinkedIn: https://www.linkedin.com/in/samwagdev

## License

This project is licensed under the MIT License.