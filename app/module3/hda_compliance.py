import os
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo


COMPLETED_STATUSES = {
    "Completed",
    "Closed",
    "Archived",
    "Telah Diselesaikan",
    "Ditutup",
    "Diarkib",
}
APP_TIMEZONE = os.getenv("APP_TIMEZONE", "Asia/Kuala_Lumpur")


def _parse_date(value):
    if value is None:
        return None

    try:
        return datetime.strptime(str(value)[:10], "%Y-%m-%d").date()
    except (TypeError, ValueError):
        return None


def _today_app_timezone():
    try:
        return datetime.now(ZoneInfo(APP_TIMEZONE)).date()
    except Exception:
        if APP_TIMEZONE == "Asia/Kuala_Lumpur":
            return (datetime.now(timezone.utc) + timedelta(hours=8)).date()
        return date.today()


def calculate_hda_compliance(reported_date, completed_date, status, today=None):
    reported_date_obj = _parse_date(reported_date)
    if reported_date_obj is None:
        return None

    if status in COMPLETED_STATUSES:
        completed_date_obj = _parse_date(completed_date)
        if completed_date_obj is None:
            return None
        days_taken = (completed_date_obj - reported_date_obj).days
    else:
        current_date = today if today is not None else _today_app_timezone()
        days_taken = (current_date - reported_date_obj).days

    return days_taken <= 30


def format_hda_compliance(compliant, status, language="en"):
    is_malay = language == "ms"
    if compliant is None:
        return "-"

    if status not in COMPLETED_STATUSES and compliant:
        return "Masih dalam tempoh 30 hari" if is_malay else "Still within the 30-day period"

    if compliant:
        return (
            "Diselesaikan dalam tempoh tiga puluh (30) hari dari tarikh notifikasi menurut HDA"
            if is_malay
            else "Rectified within thirty (30) days from date of notification pursuant to HDA"
        )

    return (
        "Tidak diselesaikan dalam tempoh tiga puluh (30) hari dari tarikh notifikasi menurut HDA"
        if is_malay
        else "Failed to Comply with 30-Day Requirement under HDA"
    )


def format_hda_report_value(compliant, status, language="en"):
    is_malay = language == "ms"
    if compliant is None:
        return "-"
    if status not in COMPLETED_STATUSES and compliant:
        return "Masih dalam tempoh 30 hari" if is_malay else "Still within the 30-day period"
    if is_malay:
        return "Ya" if compliant else "Tidak"
    return "Yes" if compliant else "No"
