from datetime import UTC, datetime

# These helpers keep tracker timestamps and latency formatting consistent
# across the SDK.


def utc_now() -> datetime:
    return datetime.now(UTC)


def to_iso(value: datetime) -> str:
    return value.isoformat().replace("+00:00", "Z")


def latency_ms(started_at: datetime, ended_at: datetime) -> int:
    return int((ended_at - started_at).total_seconds() * 1000)
