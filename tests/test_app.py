import copy

import pytest
from fastapi.testclient import TestClient

from src import app as app_module


@pytest.fixture
def client():
    with TestClient(app_module.app) as test_client:
        yield test_client


@pytest.fixture
def activity_name():
    return "Chess Club"


@pytest.fixture
def email():
    return "student@example.com"


@pytest.fixture(autouse=True)
def reset_activities():
    original_activities = copy.deepcopy(app_module.activities)
    app_module.activities.clear()
    app_module.activities.update(copy.deepcopy(original_activities))
    yield
    app_module.activities.clear()
    app_module.activities.update(copy.deepcopy(original_activities))


def test_remove_participant_from_activity(client, activity_name, email):
    # Arrange
    signup_payload = {"email": email}

    # Act
    signup_response = client.post(
        f"/activities/{activity_name}/signup",
        params=signup_payload,
    )
    delete_response = client.delete(f"/activities/{activity_name}/participants/{email}")
    activities_response = client.get("/activities")

    # Assert
    assert signup_response.status_code == 200
    assert delete_response.status_code == 200
    assert delete_response.json()["message"] == f"Removed {email} from {activity_name}"

    activity = activities_response.json()[activity_name]
    assert email not in activity["participants"]
