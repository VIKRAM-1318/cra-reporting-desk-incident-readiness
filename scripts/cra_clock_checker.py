"""Deterministic CRA Article 14 incident reporting clock & evidence checker.

Implements timezone-aware deadline calculation (24h early warning, 72h main
notification, and distinct final-report anchors for actively exploited
vulnerabilities vs severe incidents) and evidence-completeness verdicts.
This tool is for operational readiness planning only; it does not submit
reports to ENISA SRP or provide legal advice.
"""

from __future__ import annotations

import argparse
import calendar
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

VALID_INCIDENT_TYPES = {"actively_exploited_vulnerability", "severe_incident"}
VALID_EVIDENCE_STATUSES = {"ready", "partial", "missing"}


class CraValidationError(ValueError):
    """Structured validation error matching SKILL.md error shapes."""

    def __init__(self, code: str, message: str, incident_id: str | None = None) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.incident_id = incident_id

    def to_dict(self) -> dict[str, Any]:
        payload: dict[str, Any] = {"ok": False, "code": self.code, "message": self.message}
        if self.incident_id:
            payload["incident_id"] = self.incident_id
        return payload


def parse_aware_timestamp(value: Any, field_name: str, incident_id: str | None = None) -> datetime:
    """Parse an ISO 8601 timestamp and reject timezone-naive or invalid strings."""
    if not isinstance(value, str) or not value.strip():
        raise CraValidationError(
            "INVALID_TIMESTAMP",
            f"Field '{field_name}' must be a non-empty ISO 8601 timestamp with timezone offset.",
            incident_id=incident_id,
        )
    text = value.strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(text)
    except ValueError as exc:
        raise CraValidationError(
            "INVALID_TIMESTAMP",
            f"Field '{field_name}' is not a valid ISO 8601 timestamp: {value!r}.",
            incident_id=incident_id,
        ) from exc

    if dt.tzinfo is None or dt.tzinfo.utcoffset(dt) is None:
        raise CraValidationError(
            "INVALID_TIMESTAMP",
            f"Field '{field_name}' must include a timezone offset (e.g. +00:00 or Z).",
            incident_id=incident_id,
        )
    return dt


def add_one_calendar_month(dt: datetime) -> datetime:
    """Add one calendar month while preserving timezone and clamping day-of-month."""
    year = dt.year + (1 if dt.month == 12 else 0)
    month = 1 if dt.month == 12 else dt.month + 1
    max_day = calendar.monthrange(year, month)[1]
    return dt.replace(year=year, month=month, day=min(dt.day, max_day))


def evaluate_incident_readiness(payload: dict[str, Any]) -> dict[str, Any]:
    """Validate intake payload, compute CRA reporting clocks, and evaluate evidence."""
    org = payload.get("organisation_profile")
    products = payload.get("product_inventory")
    markets = payload.get("eu_market_map")
    incident = payload.get("incident_record")

    if not isinstance(org, dict) or not str(org.get("legal_name", "")).strip():
        raise CraValidationError("SCOPE_INCOMPLETE", "organisation_profile.legal_name is required.")
    if not isinstance(products, list) or not products:
        raise CraValidationError("SCOPE_INCOMPLETE", "product_inventory must be a non-empty list.")
    if not isinstance(markets, list) or not markets:
        raise CraValidationError("SCOPE_INCOMPLETE", "eu_market_map must be a non-empty list.")
    if not isinstance(incident, dict):
        raise CraValidationError("SCOPE_INCOMPLETE", "incident_record object is required.")

    incident_id = str(incident.get("incident_id", "")).strip() or "UNKNOWN-INCIDENT"
    incident_type = str(incident.get("incident_type", "")).strip().lower()
    if incident_type not in VALID_INCIDENT_TYPES:
        raise CraValidationError(
            "CLASSIFICATION_REVIEW_REQUIRED",
            f"Incident type '{incident_type}' requires human classification review.",
            incident_id=incident_id,
        )

    detection_raw = incident.get("detection_timestamp")
    detection_dt = (
        parse_aware_timestamp(detection_raw, "detection_timestamp", incident_id)
        if detection_raw is not None
        else None
    )

    awareness_raw = incident.get("awareness_timestamp")
    if awareness_raw is None or not str(awareness_raw).strip():
        raise CraValidationError(
            "AWARENESS_TIME_MISSING",
            "Reporting clocks cannot be calculated from detection time alone.",
            incident_id=incident_id,
        )
    awareness_dt = parse_aware_timestamp(awareness_raw, "awareness_timestamp", incident_id)

    if detection_dt is not None and awareness_dt < detection_dt:
        raise CraValidationError(
            "INVALID_TIMESTAMP",
            "awareness_timestamp cannot be earlier than detection_timestamp.",
            incident_id=incident_id,
        )

    early_warning_dt = awareness_dt + timedelta(hours=24)
    main_notification_dt = awareness_dt + timedelta(hours=72)

    corrective_raw = incident.get("corrective_measure_available_at")
    if incident_type == "actively_exploited_vulnerability":
        if corrective_raw is not None and str(corrective_raw).strip():
            corrective_dt = parse_aware_timestamp(
                corrective_raw, "corrective_measure_available_at", incident_id
            )
            final_anchor: str = (corrective_dt + timedelta(days=14)).isoformat()
            final_rule = "14 days after corrective measure availability"
        else:
            final_anchor = "PENDING_CORRECTIVE_MEASURE"
            final_rule = "14 days after corrective measure availability (anchor pending)"
    else:
        final_anchor = add_one_calendar_month(main_notification_dt).isoformat()
        final_rule = "1 month after 72-hour main notification"

    evidence_items = payload.get("evidence_bundle", [])
    if not isinstance(evidence_items, list):
        raise CraValidationError(
            "SCOPE_INCOMPLETE", "evidence_bundle must be a list.", incident_id=incident_id
        )

    blocking_gaps: list[dict[str, Any]] = []
    ready_count = 0
    for idx, item in enumerate(evidence_items):
        if not isinstance(item, dict) or not str(item.get("item", "")).strip():
            raise CraValidationError(
                "SCOPE_INCOMPLETE",
                f"evidence_bundle[{idx}] must be an object with a non-empty 'item' field.",
                incident_id=incident_id,
            )
        status = str(item.get("status", "missing")).strip().lower()
        if status not in VALID_EVIDENCE_STATUSES:
            raise CraValidationError(
                "REPORT_FIELD_GAP",
                f"Evidence item '{item['item']}' has invalid status '{status}'.",
                incident_id=incident_id,
            )
        if status == "ready":
            ready_count += 1
        else:
            blocking_gaps.append(
                {
                    "item": str(item["item"]).strip(),
                    "status": status,
                    "owner": str(item.get("owner") or "Unassigned").strip(),
                    "due_target": item.get("due_target"),
                }
            )

    verdict = "READY" if (evidence_items and not blocking_gaps) else "NOT READY"

    return {
        "ok": True,
        "incident_id": incident_id,
        "organisation": str(org["legal_name"]).strip(),
        "incident_type": incident_type,
        "clocks": {
            "detection_timestamp": detection_dt.isoformat() if detection_dt else None,
            "awareness_timestamp": awareness_dt.isoformat(),
            "early_warning_24h": early_warning_dt.isoformat(),
            "main_notification_72h": main_notification_dt.isoformat(),
            "final_report_anchor": final_anchor,
            "final_report_rule": final_rule,
        },
        "evidence_summary": {
            "total_items": len(evidence_items),
            "ready_items": ready_count,
            "blocking_gaps_count": len(blocking_gaps),
            "verdict": verdict,
        },
        "blocking_gaps": blocking_gaps,
        "disclaimer": (
            "Operational readiness check only. No ENISA SRP report was submitted "
            "and no external CSIRT or regulator was contacted."
        ),
    }


def format_markdown(report: dict[str, Any]) -> str:
    """Render a CRA readiness report as Markdown."""
    clocks = report["clocks"]
    summary = report["evidence_summary"]
    lines = [
        f"# CRA Incident Readiness Report — {report['incident_id']}",
        "",
        f"- **Organisation:** {report['organisation']}",
        f"- **Classification:** `{report['incident_type']}`",
        f"- **Awareness Timestamp:** `{clocks['awareness_timestamp']}`",
        f"- **Early Warning (24h):** `{clocks['early_warning_24h']}`",
        f"- **Main Notification (72h):** `{clocks['main_notification_72h']}`",
        f"- **Final Report Anchor:** `{clocks['final_report_anchor']}` ({clocks['final_report_rule']})",
        "",
        f"## Verdict: {summary['verdict']} ({summary['ready_items']}/{summary['total_items']} evidence items ready)",
        "",
    ]
    if report["blocking_gaps"]:
        lines.extend(
            [
                "| Missing / Partial Evidence | Status | Owner | Due Target |",
                "| --- | --- | --- | --- |",
            ]
        )
        for gap in report["blocking_gaps"]:
            lines.append(
                f"| {gap['item']} | {gap['status']} | {gap['owner']} | {gap['due_target'] or 'TBD'} |"
            )
    lines.extend(["", f"> {report['disclaimer']}"])
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for evaluating a CRA incident readiness JSON file."""
    parser = argparse.ArgumentParser(
        description="Calculate CRA 24h/72h/final reporting clocks and evidence readiness."
    )
    parser.add_argument("input_file", type=Path, help="Path to JSON incident payload.")
    parser.add_argument(
        "--format",
        choices=("json", "markdown"),
        default="markdown",
        help="Output format (default: markdown).",
    )
    args = parser.parse_args(argv)

    try:
        payload = json.loads(args.input_file.read_text(encoding="utf-8"))
        report = evaluate_incident_readiness(payload)
    except FileNotFoundError:
        print(f"ERROR [INPUT_NOT_FOUND]: File not found: {args.input_file}", file=sys.stderr)
        return 2
    except json.JSONDecodeError as exc:
        print(f"ERROR [INVALID_JSON]: {exc}", file=sys.stderr)
        return 2
    except CraValidationError as exc:
        print(json.dumps(exc.to_dict()), file=sys.stderr)
        return 1

    if args.format == "json":
        print(json.dumps(report, indent=2))
    else:
        print(format_markdown(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
