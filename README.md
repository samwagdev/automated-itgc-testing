
# Automated ITGC Testing Tool

![Status](https://img.shields.io/badge/Status-In%20Development-orange)
![Python](https://img.shields.io/badge/Python-3.14-blue)
![Tests](https://img.shields.io/badge/Tests-7%20Passed-brightgreen)
![License](https://img.shields.io/badge/License-MIT-green)

## Overview

The Automated ITGC Testing Tool is an independent software project exploring how automation can improve the efficiency, consistency, and reliability of IT General Controls (ITGC) testing.

The project focuses on structured evidence analysis, automated control testing, exception identification, and standardized reporting.

Future development will explore AI-assisted audit analysis.

## Current Release: Prototype v0.1

The first functional prototype implements terminated user access testing using synthetic employee and system access records.

### Current Capabilities

- Automated CSV evidence ingestion
- Employee and system account reconciliation
- Terminated user access testing
- Potential control exception identification
- Preliminary risk classification
- Unmatched employee record validation
- Duplicate employee record validation
- Automated CSV exception reporting
- Automated software testing

## Demonstration Results

Results from the initial synthetic dataset:

| Metric | Result |
|---|---:|
| Employee records processed | 10 |
| System accounts reviewed | 10 |
| Terminated user accounts | 4 |
| Disabled terminated accounts | 1 |
| Potential exceptions identified | 3 |
| High-risk exceptions | 1 |
| Medium-risk exceptions | 2 |
| Automated software tests passed | 7/7 |

Risk classifications are preliminary prototype rules and do not represent formal audit conclusions.

## Features

| Feature | Status |
|---|---|
| Terminated User Testing | Prototype implemented |
| CSV Evidence Ingestion | Implemented |
| Basic Evidence Validation | Implemented |
| Exception Reporting | CSV prototype implemented |
| Automated Software Testing | 7 tests passing |
| User Access Testing | Planned |
| Privileged Access Testing | Planned |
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
├── data/
│   ├── employees.csv
│   └── user_access.csv
├── reports/
│   └── terminated_user_exceptions.csv
├── src/
│   └── terminated_user_testing.py
├── tests/
│   └── test_terminated_users.py
├── requirements.txt
├── requirements-dev.txt
├── .gitignore
├── LICENSE
└── README.md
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

### Run the Testing Engine

```powershell
.\.venv\Scripts\python.exe src\terminated_user_testing.py
```

The generated exception report is saved to:

`reports/terminated_user_exceptions.csv`

### Run Automated Tests

```powershell
.\.venv\Scripts\python.exe -m pytest tests -v
```

## Development Roadmap

- [x] Repository initialization
- [x] Development environment configuration
- [x] Initial project structure
- [x] Synthetic audit dataset generation
- [x] Terminated user testing prototype
- [x] CSV exception report generation
- [x] Initial automated test suite
- [x] Dependency documentation
- [ ] Additional control testing modules
- [ ] Advanced evidence validation
- [ ] Automated Excel reporting
- [ ] Interactive dashboard
- [ ] AI integration
- [ ] Continuous integration
- [ ] Version 1.0 release

## Development Log

### December 14, 2026 — Prototype v0.1

- Established the Python development environment.
- Created synthetic employee and system access datasets.
- Implemented the first terminated user access testing module.
- Successfully identified three deliberately introduced exceptions.
- Implemented preliminary risk classification.
- Generated a structured CSV exception report.
- Developed and passed seven automated software tests.
- Documented application and development dependencies.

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
