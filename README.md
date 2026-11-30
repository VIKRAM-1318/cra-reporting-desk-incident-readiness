# CRA Reporting Desk — Incident Readiness

**Be ready to report a security incident to EU regulators on time — 24 hours, 72 hours, final report — with the evidence to back it.**

- **Agensi:** https://agensi.io/skills/cra-reporting-desk-incident-readiness — Free — was $79, made free 30 Nov 2026
- **Version:** 1.1.0 (senior rework; was 1.0.0 in the live SKILL.md file)
- **Uses / reviews on Agensi (checked 30 Nov 2026):** 0 uses, 0 reviews — no results are claimed here.

**GitHub:** [https://github.com/VIKRAM-1318/cra-reporting-desk-incident-readiness](https://github.com/VIKRAM-1318/cra-reporting-desk-incident-readiness)

## Who this is for

US manufacturers selling connected devices into the EU (Germany, France, Ireland). Honest scope note: this is the EU Cyber Resilience Act only. It does not cover US incident reporting — no CISA or SEC rules are in this skill.

## What you get

A gated, evidence-first workflow that returns a verdict (PASS / CONDITIONAL / BLOCKED / UNKNOWN) with a findings table, the evidence behind each finding, and a concrete fix or next step for each one. Unknowns are marked UNKNOWN — never passed.

## Sample input

- Organisation profile: connected gateway manufacturer (fictional), products sold in Germany / France / Ireland
- Named primary and backup representatives, current escalation policy
- Incident: example vulnerability `VULN-EXAMPLE-07` in an example device firmware build, awareness timestamp with timezone offset
- Detection time, EU markets, patch status (fictional)

## Sample output

*All dates and items below are fictional example values, not a real incident or a real reporting outcome.*

- **Example incident:** vulnerability `VULN-EXAMPLE-07` in an example device firmware build.
- **Reporting deadline (example):** 24 hours after awareness, i.e. example date 2026-11-20, 09:00.
- **Evidence ready:** incident log entry, affected-product list, initial severity assessment, internal escalation record.
- **Evidence missing:** exploitability assessment, customer-notification draft, regulator submission draft.
- **Readiness verdict: NOT READY** — the deadline cannot be met from the evidence on hand because the exploitability assessment and the regulator submission draft are missing. The programme assigns an owner and a due time to each missing item and re-checks readiness before the deadline.

## How to run it

1. Install the skill on Agensi and load SKILL.md in your agent.
2. Supply your own real inputs (see "Sample input" above for the shape).
3. Follow the workflow in SKILL.md in order; do not skip the evidence step.
4. Read the verdict, then the findings, then the fixes.

## Honest limits

- This is not legal advice, a conformity assessment, an incident-response service, or a compliance certification.
- A qualified legal/compliance owner must confirm scope, reportability, incident classification, and deadlines.
- Never submits, amends, or withdraws an ENISA SRP notification. No SRP account, login, or submission is included. No CSIRT, regulator, customer, supplier, or media contact is made.
- Official EU sources must be checked at run time; if they are unavailable or conflict, the affected rule is marked REQUIRES_LEGAL_VERIFICATION — never filled in from memory.

## Rework notes

See REWORK-NOTES.md for exactly what changed in this senior rework, and CHANGELOG.md for the version history. Price, slug, and core purpose are unchanged.
