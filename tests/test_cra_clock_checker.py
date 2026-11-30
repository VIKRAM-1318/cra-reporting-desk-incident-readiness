"""Unit tests for scripts/cra_clock_checker.py."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from cra_clock_checker import (  # noqa: E402
    CraValidationError,
    evaluate_incident_readiness,
    main,
)


def test_sample_incident_clocks_and_not_ready_verdict() -> None:
    payload = json.loads((ROOT / "examples" / "sample-incident.json").read_text(encoding="utf-8"))
    report = evaluate_incident_readiness(payload)

    assert report["clocks"]["early_warning_24h"] == "2026-11-20T09:00:00+00:00"
    assert report["clocks"]["main_notification_72h"] == "2026-11-22T09:00:00+00:00"
    assert report["clocks"]["final_report_anchor"] == "PENDING_CORRECTIVE_MEASURE"
    assert report["evidence_summary"]["verdict"] == "NOT READY"
    assert report["evidence_summary"]["blocking_gaps_count"] == 3


def test_severe_incident_one_month_final_anchor() -> None:
    payload = json.loads((ROOT / "examples" / "sample-incident.json").read_text(encoding="utf-8"))
    payload["incident_record"]["incident_type"] = "severe_incident"
    for item in payload["evidence_bundle"]:
        item["status"] = "ready"

    report = evaluate_incident_readiness(payload)
    assert report["clocks"]["main_notification_72h"] == "2026-11-22T09:00:00+00:00"
    assert report["clocks"]["final_report_anchor"] == "2026-12-22T09:00:00+00:00"
    assert report["evidence_summary"]["verdict"] == "READY"


def test_detection_without_awareness_raises_awareness_time_missing() -> None:
    payload = json.loads((ROOT / "examples" / "sample-incident.json").read_text(encoding="utf-8"))
    payload["incident_record"]["awareness_timestamp"] = None

    with pytest.raises(CraValidationError) as exc_info:
        evaluate_incident_readiness(payload)
    assert exc_info.value.code == "AWARENESS_TIME_MISSING"


def test_timezone_naive_timestamp_rejected() -> None:
    payload = json.loads((ROOT / "examples" / "sample-incident.json").read_text(encoding="utf-8"))
    payload["incident_record"]["awareness_timestamp"] = "2026-11-19T09:00:00"

    with pytest.raises(CraValidationError) as exc_info:
        evaluate_incident_readiness(payload)
    assert exc_info.value.code == "INVALID_TIMESTAMP"


def test_cli_json_output() -> None:
    exit_code = main([str(ROOT / "examples" / "sample-incident.json"), "--format", "json"])
    assert exit_code == 0
