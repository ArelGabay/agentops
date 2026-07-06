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

    incoming_status = data.get("status")
    if not isinstance(incoming_status, str):
        return data

    normalized_status = normalize_status_value(incoming_status)

    if data.get("raw_status") is not None:
        return {
            **data,
            "status": normalized_status,
        }

    if normalized_status != incoming_status:
        return {
            **data,
            "status": normalized_status,
            "raw_status": incoming_status,
        }

    return {
        **data,
        "status": normalized_status,
    }