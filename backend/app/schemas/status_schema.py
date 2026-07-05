from typing import Any

# This file keeps shared status normalization helpers used before
# trace and span data reaches the rest of the backend.

VALID_STATUSES = {
    "success",
    "error",
    "timeout",
    "canceled",
    "in-progress",
}

STATUS_ALIASES = {
    "completed": "success",
    "failed": "error",
    "cancelled": "canceled",
    "pending": "in-progress",
    "queued": "in-progress",
}


def normalize_status_value(value: str) -> str:
    normalized = value.strip().lower().replace("_", "-").replace(" ", "-")
    return STATUS_ALIASES.get(normalized, normalized)


def normalize_status_payload(data: Any) -> Any:
    if not isinstance(data, dict):
        return data
    
    raw_status = data.get("status")
    if not isinstance(raw_status, str):
        return data
    
    return {
        **data,
        "status": normalize_status_value(raw_status),
        "raw_status": raw_status,
    }