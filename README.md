# Automated ITGC Testing Tool

![Status](https://img.shields.io/badge/Status-In%20Development-orange)
![Version](https://img.shields.io/badge/Prototype-v0.2-blue)
![Python](https://img.shields.io/badge/Python-3.14-blue)
![Tests](https://img.shields.io/badge/Tests-17%20Passed-brightgreen)
![License](https://img.shields.io/badge/License-MIT-green)

## Overview

The Automated ITGC Testing Tool is an independent software project exploring how automation can improve the efficiency, consistency, and reliability of IT General Controls (ITGC) testing.

The project focuses on structured evidence analysis, automated control testing, exception identification, and standardized reporting.

Future development will explore AI-assisted audit analysis.

## Current Release: Prototype v0.2

The current prototype implements two automated ITGC testing modules using synthetic employee, system access, and approval records.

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
- Assigns preliminary risk classifications.
- Generates a structured CSV exception report.

## Current Capabilities

- Automated CSV evidence ingestion
- Employee and system account reconciliation
- Terminated user access testing
- Privileged access authorization testing
- Potential control exception identification
- Preliminary risk classification
- Unmatched employee record validation
- Duplicate employee record validation
- Duplicate approval record validation
- Automated CSV exception reporting
- Automated software testing

## Demonstration Results

All results are based on synthetic audit evidence.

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
| Employee records processed | 10 |
| System accounts reviewed | 10 |
| Approval records processed | 2 |
| Active privileged accounts | 3 |
| Accounts passed | 1 |
| Potential exceptions identified | 2 |
| High-risk exceptions | 2 |

### Automated Software Testing

| Test Suite | Result |
|---|---:|
| Terminated User Testing | 7/7 |
| Privileged Access Testing | 10/10 |
| Total Tests Passed | 17/17 |
| Test Pass Rate | 100% |

Risk classifications are preliminary prototype rules and do not represent formal audit conclusions. Exceptions identified across different modules may relate to the same system account.

## Features

| Feature | Status |
|---|---|
| Terminated User Testing | Prototype implemented |
| Privileged Access Testing | Prototype implemented |
| CSV Evidence Ingestion | Implemented |
| Basic Evidence Validation | Implemented |
| Exception Reporting | CSV prototype implemented |
| Automated Software Testing | 17 tests passing |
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
| Git | Version control | Active |
| Streamlit | Interactive dashboard | Planned |
| OpenPyXL | Excel report generation | Planned |
| GitHub Actions | Continuous integration | Planned |

## Project Structure

```text
automated-itgc-testing/
|-- data/
|   |-- employees.csv
|   |-- user_access.csv
|   `-- access_approvals.csv
|-- reports/
|   |-- terminated_user_exceptions.csv
|   `-- privileged_access_exceptions.csv
|-- src/
|   |-- terminated_user_testing.py
|   `-- privileged_access_testing.py
|-- tests/
|   |-- test_terminated_users.py
|   `-- test_privileged_access.py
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

Generated report:

`reports/terminated_user_exceptions.csv`

### Run Privileged Access Testing

```powershell
.\.venv\Scripts\python.exe src\privileged_access_testing.py
```

Generated report:

`reports/privileged_access_exceptions.csv`

### Run All Automated Tests

```powershell
.\.venv\Scripts\python.exe -m pytest tests -v
```

## Development Roadmap

- [x] Repository initialization
- [x] Development environment configuration
- [x] Initial project structure
- [x] Synthetic audit dataset generation
- [x] Terminated user testing prototype
- [x] Privileged access testing prototype
- [x] CSV exception report generation
- [x] Automated test suites for both modules
- [x] Dependency documentation
- [ ] Additional control testing modules
- [ ] Advanced evidence validation
- [ ] Automated Excel reporting
- [ ] Interactive dashboard
- [ ] AI integration
- [ ] Continuous integration
- [ ] Version 1.0 release

## Development Log

### December 20, 2026 - Prototype v0.2

- Created a synthetic access approval dataset.
- Implemented privileged access authorization testing.
- Identified two deliberately introduced privileged access exceptions.
- Added approval evidence validation.
- Generated a dedicated privileged access exception report.
- Developed 10 additional automated software tests.
- Successfully passed all 17 automated tests across both modules.

### December 14, 2026 - Prototype v0.1

- Established the Python development environment.
- Created synthetic employee and system access datasets.
- Implemented the first terminated user access testing module.
- Successfully identified three deliberately introduced exceptions.
- Implemented preliminary risk classification.
- Generated a structured CSV exception report.
- Developed and passed seven automated software tests.
- Documented application and development dependencies.

## Current Limitations

- Testing is limited to structured synthetic CSV evidence.
- Privileged access testing currently focuses on active administrator accounts.
- Approval timing and approver authority are not yet validated.
- Each account is expected to have at most one approval record.
- Risk classifications are based on preliminary rules.
- The current prototype does not use artificial intelligence.

## Security and Data Privacy

This project uses exclusively synthetic and fictional audit data.

No confidential company information, proprietary audit methodologies, internal control documentation, or real employee records are included.

## Disclaimer

This is an independent educational and professional development project. It is not affiliated with or endorsed by any employer.

The tool supports exploratory audit analysis and does not replace professional auditor judgment or formal control testing requirements.

The current prototype is rule-based and is not production-ready.

## Author

**Samuel Wagner**

IT Audit | Cybersecurity | AI Engineering | Software Development

- GitHub: https://github.com/samwagdev
- LinkedIn: https://www.linkedin.com/in/samwagdev

## License

This project is licensed under the MIT License.