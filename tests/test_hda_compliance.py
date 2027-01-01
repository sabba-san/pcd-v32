from datetime import date
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app" / "module3"))

from hda_compliance import (
    calculate_hda_compliance,
    format_hda_compliance,
    format_hda_report_value,
)


@pytest.mark.parametrize(
    ("completed_date", "expected"),
    [
        ("2026-03-06", False),
        ("2026-01-31", True),
        ("2026-02-01", False),
    ],
)
def test_completed_cases_use_the_30_day_limit(completed_date, expected):
    assert calculate_hda_compliance(
        "2026-01-01", completed_date, "Completed"
    ) is expected


def test_datetime_strings_are_parsed_by_date_portion():
    assert calculate_hda_compliance(
        "2026-01-01 09:30:00",
        "2026-01-31 18:45:00",
        "Closed",
    ) is True


@pytest.mark.parametrize(
    ("today", "expected"),
    [
        (date(2026, 1, 5), True),
        (date(2026, 2, 8), False),
    ],
)
def test_open_cases_use_elapsed_days(today, expected):
    assert calculate_hda_compliance(
        "2026-01-01", None, "In Progress", today=today
    ) is expected


@pytest.mark.parametrize("reported_date", [None, "not-a-date"])
def test_missing_or_unreadable_reported_date_is_unknown(reported_date):
    assert calculate_hda_compliance(
        reported_date, "2026-01-31", "Completed"
    ) is None


@pytest.mark.parametrize(
    ("compliant", "status", "language", "expected"),
    [
        (True, "In Progress", "en", "Still within the 30-day period"),
        (True, "Dalam Tindakan", "ms", "Masih dalam tempoh 30 hari"),
        (None, "Completed", "en", "-"),
    ],
)
def test_hda_text_preserves_pending_and_unknown_states(
    compliant, status, language, expected
):
    assert format_hda_compliance(compliant, status, language) == expected


@pytest.mark.parametrize(
    ("compliant", "language", "expected"),
    [
        (
            True,
            "en",
            "Rectified within thirty (30) days from date of notification pursuant to HDA",
        ),
        (
            True,
            "ms",
            "Diselesaikan dalam tempoh tiga puluh (30) hari dari tarikh notifikasi menurut HDA",
        ),
        (False, "en", "Failed to Comply with 30-Day Requirement under HDA"),
        (
            False,
            "ms",
            "Tidak diselesaikan dalam tempoh tiga puluh (30) hari dari tarikh notifikasi menurut HDA",
        ),
    ],
)
def test_completed_pdf_wording_is_unchanged(compliant, language, expected):
    assert format_hda_compliance(compliant, "Completed", language) == expected


def test_ai_report_values_preserve_completed_flags_and_pending_wording():
    assert format_hda_report_value(True, "Completed", "en") == "Yes"
    assert format_hda_report_value(True, "In Progress", "en") == (
        "Still within the 30-day period"
    )
    assert format_hda_report_value(None, "Completed", "en") == "-"
