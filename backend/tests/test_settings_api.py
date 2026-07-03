from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import SettingsPreference


def seed_settings_preference(
    db_session: Session,
    *,
    workspace_name: str = "AgentOps Demo",
    timezone: str = "Asia/Jerusalem",
    theme_preference: str = "dark",
    accent_color: str = "emerald",
) -> SettingsPreference:
    preference = SettingsPreference(
        workspace_name=workspace_name,
        timezone=timezone,
        theme_preference=theme_preference,
        accent_color=accent_color,
    )
    db_session.add(preference)
    db_session.commit()
    return preference


def test_get_settings_summary_returns_expected_sections(
    client: TestClient,
) -> None:
    response = client.get("/settings/summary")

    assert response.status_code == 200
    data = response.json()

    assert set(data) == {
        "app",
        "preferences",
        "capabilities",
        "unavailable_features",
    }
    assert set(data["app"]) == {
        "name",
        "environment",
        "version",
    }
    assert set(data["preferences"]) == {
        "workspace_name",
        "timezone",
        "theme_preference",
        "accent_color",
    }


def test_get_settings_summary_returns_default_preferences_when_none_exist(
    client: TestClient,
) -> None:
    response = client.get("/settings/summary")

    assert response.status_code == 200
    data = response.json()

    assert data["preferences"] == {
        "workspace_name": "AgentOps API",
        "timezone": "UTC",
        "theme_preference": "dark",
        "accent_color": "violet",
    }


def test_get_settings_summary_returns_persisted_preferences(
    client: TestClient,
    db_session: Session,
) -> None:
    seed_settings_preference(
        db_session,
        workspace_name="AgentOps Demo",
        timezone="Asia/Jerusalem",
        theme_preference="dark",
        accent_color="emerald",
    )

    response = client.get("/settings/summary")

    assert response.status_code == 200
    data = response.json()

    assert data["preferences"] == {
        "workspace_name": "AgentOps Demo",
        "timezone": "Asia/Jerusalem",
        "theme_preference": "dark",
        "accent_color": "emerald",
    }


def test_get_settings_summary_returns_capabilities_and_unavailable_features(
    client: TestClient,
    db_session: Session,
) -> None:
    response = client.get("/settings/summary")

    assert response.status_code == 200
    data = response.json()

    capability_names = {capability["name"] for capability in data["capabilities"]}
    unavailable_feature_names = {
        feature["name"] for feature in data["unavailable_features"]
        }

    assert capability_names == {
        "Trace ingestion",
        "Span ingestion",
        "Evaluations",
        "Dashboard summary",
        "Python SDK",
        "LangChain callback",
    }

    assert unavailable_feature_names == {
        "API key management",
        "Billing",
        "Notification delivery",
        "Evaluation configuration",
        "Evaluation dimensions",
    }


def test_update_settings_preferences_creates_preferences_when_none_exist(
    client: TestClient,
    db_session: Session,
) -> None:
    response = client.put(
        "/settings/preferences",
        json={
            "workspace_name": "AgentOps Demo",
            "timezone": "Asia/Jerusalem",
            "theme_preference": "dark",
            "accent_color": "emerald",
        },
    )

    assert response.status_code == 200
    assert response.json() == {
        "workspace_name": "AgentOps Demo",
        "timezone": "Asia/Jerusalem",
        "theme_preference": "dark",
        "accent_color": "emerald",
    }

    summary_response = client.get("/settings/summary")

    assert summary_response.status_code == 200
    assert summary_response.json()["preferences"] == {
        "workspace_name": "AgentOps Demo",
        "timezone": "Asia/Jerusalem",
        "theme_preference": "dark",
        "accent_color": "emerald",
    }


def test_update_settings_preferences_updates_existing_preferences(
    client: TestClient,
    db_session: Session,
) -> None:
    seed_settings_preference(
        db_session,
        workspace_name="Old Workspace",
        timezone="UTC",
        theme_preference="dark",
        accent_color="violet",
    )

    response = client.put(
        "/settings/preferences",
        json={
            "workspace_name": "New Workspace",
            "timezone": "Europe/Berlin",
            "theme_preference": "dark",
            "accent_color": "amber",
        },
    )

    assert response.status_code == 200
    assert response.json() == {
        "workspace_name": "New Workspace",
        "timezone": "Europe/Berlin",
        "theme_preference": "dark",
        "accent_color": "amber",
    }

    summary_response = client.get("/settings/summary")

    assert summary_response.status_code == 200
    assert summary_response.json()["preferences"] == {
        "workspace_name": "New Workspace",
        "timezone": "Europe/Berlin",
        "theme_preference": "dark",
        "accent_color": "amber",
    }


def test_update_settings_preferences_does_not_create_duplicate_rows(
    client: TestClient,
    db_session: Session,
) -> None:
    seed_settings_preference(
        db_session,
        workspace_name="Original Workspace",
        timezone="UTC",
        theme_preference="dark",
        accent_color="violet",
    )

    first_response = client.put(
        "/settings/preferences",
        json={
            "workspace_name": "Workspace One",
            "timezone": "Asia/Jerusalem",
            "theme_preference": "dark",
            "accent_color": "emerald",
        },
    )
    second_response = client.put(
        "/settings/preferences",
        json={
            "workspace_name": "Workspace Two",
            "timezone": "Europe/Berlin",
            "theme_preference": "dark",
            "accent_color": "amber",
        },
    )

    assert first_response.status_code == 200
    assert second_response.status_code == 200

    preferences = db_session.query(SettingsPreference).all()

    assert len(preferences) == 1
    assert preferences[0].workspace_name == "Workspace Two"
    assert preferences[0].timezone == "Europe/Berlin"
    assert preferences[0].theme_preference == "dark"
    assert preferences[0].accent_color == "amber"


def test_update_settings_preferences_returns_422_for_invalid_theme_preference(
    client: TestClient,
) -> None:
    response = client.put(
        "/settings/preferences",
        json={
            "workspace_name": "AgentOps Demo",
            "timezone": "Asia/Jerusalem",
            "theme_preference": "light",
            "accent_color": "emerald",
        },
    )

    assert response.status_code == 422


def test_update_settings_preferences_returns_422_for_invalid_accent_color(
    client: TestClient,
) -> None:
    response = client.put(
        "/settings/preferences",
        json={
            "workspace_name": "AgentOps Demo",
            "timezone": "Asia/Jerusalem",
            "theme_preference": "dark",
            "accent_color": "red",
        },
    )

    assert response.status_code == 422


def test_update_settings_preferences_returns_422_for_missing_required_fields(
    client: TestClient,
) -> None:
    response = client.put(
        "/settings/preferences",
        json={
            "workspace_name": "AgentOps Demo",
            "timezone": "Asia/Jerusalem",
        },
    )

    assert response.status_code == 422
