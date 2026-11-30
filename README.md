# CRA Reporting Desk — Incident Readiness

Operational reporting-readiness toolkit for the **EU Cyber Resilience Act (CRA Article 14 & Article 16)** — model timezone-aware **24-hour early warning**, **72-hour main notification**, and **final-report** clocks, audit evidence completeness, and assign blocking gap owners before an incident hits the deadline.

- **Agensi Listing:** https://agensi.io/skills/cra-reporting-desk-incident-readiness (Free)
- **License:** MIT — see [LICENSE](LICENSE)

---

## Project Overview

Manufacturers of products with digital elements placed on the EU market face strict staged incident reporting timelines under the Cyber Resilience Act:

- **24 hours** from awareness for an early warning
- **72 hours** from awareness for the main notification
- **Final report** anchored either **14 days** after a corrective measure is available (actively exploited vulnerability) or **1 month** after the 72-hour notification (severe incident)

This repository provides:

1. **A structured operating workflow (`SKILL.md`)** covering product/market scope, timestamp governance, role matrices, stage checklists, draft templates, and tabletop exercises.
2. **A deterministic Python clock & evidence checker (`scripts/cra_clock_checker.py`)** that validates timezone-aware ISO 8601 timestamps, rejects clock calculation from detection time alone (`AWARENESS_TIME_MISSING`), computes all three reporting anchors, and flags blocking evidence gaps.

> **Scope Notice:** This repository supports operational readiness planning only. It does not provide legal advice, does not submit or amend ENISA SRP notifications, and does not contact CSIRTs or regulators.

---

## Key Features

- **Strict Timestamp Discipline:** Enforces timezone-aware ISO 8601 strings (`INVALID_TIMESTAMP` if naive) and separates `detection_timestamp` from `awareness_timestamp`.
- **Distinct Final-Report Anchors:** Computes `+14 days` from `corrective_measure_available_at` for actively exploited vulnerabilities, or `+1 calendar month` from the 72-hour notification for severe incidents.
- **Evidence Completeness Audit:** Tracks each required evidence item as `ready`, `partial`, or `missing` with an owner and due target.
- **Rule-Based Readiness Verdict:** Returns `READY` only when all required evidence items are `ready`; otherwise returns `NOT READY` with the blocking gap register.
- **Structured Error Contracts:** Emits machine-readable errors (`AWARENESS_TIME_MISSING`, `INVALID_TIMESTAMP`, `CLASSIFICATION_REVIEW_REQUIRED`, `SCOPE_INCOMPLETE`) without stack traces.

---

## Architecture & Workflow

```mermaid
flowchart TD
    A["Intake JSON (Org, Products, EU Markets, Incident, Evidence)"] --> B{"Scope & Classification Check"}
    B -- "Missing scope / unknown type" --> E["Structured Error (SCOPE_INCOMPLETE / CLASSIFICATION_REVIEW_REQUIRED)"]
    B -- "Valid" --> C{"Timezone-Aware Awareness Timestamp?"}
    C -- "Missing or Naive" --> F["Structured Error (AWARENESS_TIME_MISSING / INVALID_TIMESTAMP)"]
    C -- "Valid ISO 8601 + Offset" --> D["Compute 24h Early Warning & 72h Main Clocks"]
    D --> G{"Incident Type"}
    G -- "Actively Exploited Vulnerability" --> H["Final Anchor: Corrective Measure + 14d (or Pending)"]
    G -- "Severe Incident" --> I["Final Anchor: 72h Notification + 1 Month"]
    H --> J["Audit Evidence Bundle -> READY / NOT READY"]
    I --> J
```

---

## UI & Incident Desk Wireframe

```text
+----------------------------------------------------------------------------------+
| CRA REPORTING DESK                               Incident: VULN-EXAMPLE-07       |
| Org: Example Gateway Inc. (EU Markets: DE, FR, IE)                               |
+----------------------------------------------------------------------------------+
| REPORTING CLOCKS (UTC / Offset-Aware)                                            |
|   Detection Time   : 2026-11-19T07:30:00+00:00                                   |
|   Awareness Time   : 2026-11-19T09:00:00+00:00  [Clock Anchor]                   |
|   Early Warning    : 2026-11-20T09:00:00+00:00  (+24h)                           |
|   Main Notification: 2026-11-22T09:00:00+00:00  (+72h)                           |
|   Final Report     : PENDING_CORRECTIVE_MEASURE (+14d from patch availability)   |
+----------------------------------------------------------------------------------+
| EVIDENCE VERDICT: [ NOT READY ]  (4 / 7 items ready, 3 blocking gaps)            |
|----------------------------------------------------------------------------------|
| Missing Item                 | Status  | Owner | Due Target                      |
|------------------------------+---------+-------+---------------------------------|
| Exploitability assessment    | missing | PSIRT | 2026-11-20T03:00:00+00:00       |
| Customer-notification draft  | missing | Comms | 2026-11-20T06:00:00+00:00       |
| Regulator submission draft   | missing | Legal | 2026-11-20T07:00:00+00:00       |
+----------------------------------------------------------------------------------+
```

### Listing Visual

![CRA Reporting Desk Agensi listing](assets/proof-5-seven-free.png)

---

## Repository Structure

```text
cra-reporting-desk-incident-readiness/
├── SKILL.md                       # CRA reporting readiness workflow & checklists
├── scripts/
│   └── cra_clock_checker.py       # Zero-dependency Python clock & evidence CLI
├── tests/
│   └── test_cra_clock_checker.py  # Automated unit & CLI tests (pytest)
├── examples/
│   ├── sample-incident.json       # Fictional gateway vulnerability payload
│   └── sample-output.md           # Worked tabletop readiness example
├── assets/
│   └── proof-5-seven-free.png     # Agensi listing screenshot
├── CHANGELOG.md
├── LICENSE
└── README.md
```

---

## Setup & Installation

The clock and evidence checker uses Python 3.10+ standard library modules only—no external runtime packages or API keys are required.

```powershell
git clone https://github.com/VIKRAM-1318/cra-reporting-desk-incident-readiness.git
cd cra-reporting-desk-incident-readiness
python --version
```

To run the test suite, ensure `pytest` is installed:

```powershell
pip install pytest
```

---

## Usage

### 1. Run the CRA Clock & Evidence Checker CLI

Render a Markdown readiness report:

```powershell
python scripts/cra_clock_checker.py examples/sample-incident.json
```

Render structured JSON output:

```powershell
python scripts/cra_clock_checker.py examples/sample-incident.json --format json
```

### 2. Operational Workflow (`SKILL.md`)

Load `SKILL.md` into your workspace runner with your organisation profile, product inventory, EU market list, incident timestamps, and current European Commission / ENISA guidance.

---

## Testing & Verification

Run syntax compilation and the unit test suite:

```powershell
python -m py_compile scripts/cra_clock_checker.py tests/test_cra_clock_checker.py
python -m pytest -v
```

---

## Security & Data Hygiene

- **No SRP integration:** Never submits, amends, or withdraws an ENISA SRP notification.
- **No external outreach:** Never contacts CSIRTs, regulators, customers, or media.
- **Minimal incident data:** Do not place credentials, unredacted exploit payloads, or unnecessary personal data in incident JSON payloads.

---

## License

MIT — see [LICENSE](LICENSE).
