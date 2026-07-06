from locale import normalize
from typing import Any, TypedDict


class ExtractedProviderStatus(TypedDict):
    raw_status: str


def extract_openai_status(response: Any) -> ExtractedProviderStatus:
    raw_status = response["raw_status"]
    return {"raw_status": raw_status}


def extract_anthropic_status(response: Any) -> ExtractedProviderStatus:
    raw_status = response["raw_status"]
    return {"raw_status": raw_status}


def extract_gemini_status(response: Any) -> ExtractedProviderStatus:
    raw_status = response["raw_status"]
    return {"raw_status": raw_status}

def extract_provider_status(provider: str, response: Any) -> ExtractedProviderStatus:
    normalized_provider = provider.strip().lower()

    if normalized_provider == "openai":
        return extract_openai_status(response)
    
    if normalized_provider == "anthropic":
        return extract_anthropic_status(response)
    
    if normalized_provider == "gemini":
        return extract_anthropic_status(response)
    
    raise ValueError(f"Unsupported provider '{provider}'.")
