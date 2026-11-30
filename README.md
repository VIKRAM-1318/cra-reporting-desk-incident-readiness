# CRA Reporting Desk — Incident Readiness

Be ready to report a security incident to EU regulators on time — 24 hours, 72 hours, final report — with the evidence to back it.

- **Agensi:** https://agensi.io/skills/cra-reporting-desk-incident-readiness — **Free** (was $79, made free 30 Nov 2026)
- **Version:** 1.2 live on Agensi (30 Nov 2026)
- **License:** MIT — see [LICENSE](LICENSE)
- **Uses / reviews on Agensi (checked 30 Nov 2026):** 0 uses, 0 reviews — no results are claimed here.

## Project Overview

Manufacturers of products with digital elements sold in the EU must report certain incidents to regulators on a staged clock — an early warning within 24 hours of awareness, a main notification within 72 hours, and a final report later. Missing the clock is a compliance failure, and the clock cannot be met from memory: it needs a product scope, named responsible people, an evidence map, and staged report drafts prepared in advance. This skill builds that operating pack — product scope, 24/72-hour clocks, evidence maps, roles, and staged report drafts — and checks readiness against it. It never submits anything and gives no legal advice.

## Key Features

- **Staged reporting clocks** — separate early-warning (24 h), main-notification (72 h), and final-report clocks modelled from the awareness timestamp.
- **Product and manufacturer scope** — maps products with digital elements, EU markets, and CRA classification to the reporting duty.
- **Evidence completeness checks** — each required evidence item is tracked as ready, partial, or missing, with an owner and a due time.
- **Staged report drafts** — early-warning, main-notification, and final-report drafts prepared from the evidence on hand.
- **Roles and escalation** — named primary and backup representatives, escalation policy, and tabletop readiness exercises.
- **Rule-based readiness verdicts** — READY / NOT READY, with blocking gaps listed and owned.
- **Official-source discipline** — current CRA reporting guidance is verified from official EU sources at run time; if sources are unavailable or conflict, the affected rule is marked `REQUIRES_LEGAL_VERIFICATION` — never filled in from memory.

## Architecture

Workflow defined in `SKILL.md`, run in order:

1. **Scope** — structure the product and manufacturer scope evidence: products with digital elements, EU markets, CRA classification.
2. **Verify guidance** — check the current CRA reporting guidance from official EU sources (EC and ENISA).
3. **Model the clocks** — separate early-warning, main-notification, and final-report clocks from the awareness timestamp, with timezone handling.
4. **Map responsibility** — named representatives and backups, markets, and evidence owners.
5. **Map evidence** — incident facts, awareness timestamps, responsible roles, and evidence to the staged reporting process.
6. **Draft reports** — staged report drafts and evidence completeness checks.
7. **Escalation and rehearsal** — incident escalation design and tabletop readiness exercises.
8. **Readiness verdict** — READY only when every blocking item has evidence; otherwise NOT READY with the gaps, owners, and due times listed, re-checked before the deadline.

## Technology Stack

- **Workflow-only skill — no code ships in this repo.** The skill is a Markdown instruction set (`SKILL.md`) executed by an AI agent.
- **Runs on any tool-using AI agent** — the workflow is explicit steps with rule-based verdicts; it does not depend on model-specific suggestions, provider keys, or any particular model.
- **Run-time dependency:** web access to official EC and ENISA guidance. If the agent has no browser access, the user must supply the current guidance documents.
- **Output formats:** staged report drafts (Markdown), evidence map, readiness verdict.

## Repository Structure

```text
cra-reporting-desk-incident-readiness/
├── SKILL.md                  # The Agensi skill: mission, workflow, verdicts
├── README.md                 # This file
├── LICENSE                   # MIT
├── CHANGELOG.md              # Version history
├── .gitignore
├── examples/
│   └── sample-output.md      # Worked example output (fictional data)
└── assets/
    └── proof-5-seven-free.png  # Proof: skill listed Free on Agensi
```

## Installation and Configuration

There is nothing to install — this repo contains the skill text, not software. To use it:

1. Install the skill on Agensi (free) or load `SKILL.md` directly into your AI agent.
2. No environment variables, API keys, accounts, or dependencies are needed.
3. The agent needs web access to official EU sources at run time, or the user must supply the current Commission/ENISA guidance documents.

## Usage

1. Load `SKILL.md` in your agent (Claude Code, Cursor, or any tool-using agent with file access).
2. Supply your own real inputs — never paste production secrets, credentials, or raw personal data:
   - Organisation profile and products sold in the EU
   - Named primary and backup representatives, current escalation policy
   - Incident or vulnerability evidence: detection time, awareness timestamp with timezone offset, EU markets, patch status
3. The agent runs the workflow in order and records evidence as it goes.
4. Read the readiness verdict first (READY / NOT READY), then the missing items with their owners and due times.
5. Fix the top gap, re-run, and keep the evidence pack — readiness is only as good as the evidence behind it.

### Verified sample output

Fictional example data only — Example Gateway Inc., an Ohio manufacturer selling a connected gateway in Germany, France, and Ireland; example vulnerability `VULN-EXAMPLE-07` in an example device firmware build. All dates and items are fictional, not a real incident or a real reporting outcome.

- **Reporting deadline (example):** 24 hours after awareness, i.e. example date 2026-11-20, 09:00.
- **Evidence ready:** incident log entry, affected-product list, initial severity assessment, internal escalation record.
- **Evidence missing:** exploitability assessment, customer-notification draft, regulator submission draft.
- **Readiness verdict: NOT READY** — the deadline cannot be met from the evidence on hand because the exploitability assessment and the regulator submission draft are missing. The programme assigns an owner and a due time to each missing item and re-checks readiness before the deadline.

A second worked example is in `examples/sample-output.md`: Example Devices Ltd, 2 connected products, no named incident owner, no product classification list, no severity triage clock — verdict **NOT READY, 3 blocking gaps**.

## Screenshots / Visuals

![Agensi listing proof: this skill is Free, with six other skills made free the same day](assets/proof-5-seven-free.png)

## Testing

There is no runnable script in this repo, so there is no automated test suite to run. Verification is by inspection against the skill's own rules:

- The sample output was checked against the readiness rule: the NOT READY verdict follows from missing evidence items (exploitability assessment, regulator submission draft) that block the 24-hour deadline, each assigned an owner and a due time.
- The worked example in `examples/sample-output.md` was checked the same way: 3 blocking gaps, each with a concrete next step.

## Security

- The skill never submits, amends, or withdraws an ENISA SRP notification. No SRP account, login, or submission is included.
- No CSIRT, regulator, customer, supplier, or media contact is made.
- No credentials or personal data are stored in the evidence pack; treat all supplied records as sensitive and keep them in the user's own environment.

## Limitations and Future Development

- **Honest scope: EU Cyber Resilience Act only.** It does not cover US incident reporting — no CISA or SEC rules are in this skill.
- This is not legal advice, a conformity assessment, an incident-response service, or a compliance certification.
- A qualified legal/compliance owner must confirm scope, reportability, incident classification, and deadlines.
- Official EU sources must be checked at run time; if they are unavailable or conflict, the affected rule is marked `REQUIRES_LEGAL_VERIFICATION` — never filled in from memory.
- Not script-first: no runnable script ships with this skill yet — the workflow is executed by the agent following `SKILL.md`. A scripted clock-and-evidence checker is the logical next addition; it does not exist yet.

## License

MIT — see [LICENSE](LICENSE).
