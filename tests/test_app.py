from fastapi.testclient import TestClient
from src.app import app

client = TestClient(app)


def test_root_redirects_to_static_index():
    response = client.get("/", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"


def test_get_activities_returns_activity_data():
    response = client.get("/activities")
    assert response.status_code == 200
    activities = response.json()
    assert isinstance(activities, dict)
    assert "Chess Club" in activities
    assert "participants" in activities["Chess Club"]


def test_signup_for_activity_adds_participant():
    activity_name = "Chess Club"
    email = "teststudent@mergington.edu"

    # Ensure fresh signup
    response = client.post(f"/activities/{activity_name}/signup", params={"email": email})
    assert response.status_code == 200
    assert response.json()["message"] == f"Signed up {email} for {activity_name}"

    # Confirm participant exists in the activity list
    response = client.get("/activities")
    participants = response.json()[activity_name]["participants"]
    assert email in participants


def test_duplicate_signup_returns_400():
    activity_name = "Chess Club"
    email = "duplicate@student.mergington.edu"

    response = client.post(f"/activities/{activity_name}/signup", params={"email": email})
    assert response.status_code == 200

    duplicate_response = client.post(f"/activities/{activity_name}/signup", params={"email": email})
    assert duplicate_response.status_code == 400
    assert duplicate_response.json()["detail"] == "Student already signed up"


def test_unregister_participant_from_activity():
    activity_name = "Programming Class"
    email = "remove@student.mergington.edu"

    response = client.post(f"/activities/{activity_name}/signup", params={"email": email})
    assert response.status_code == 200

    delete_response = client.delete(f"/activities/{activity_name}/signup", params={"email": email})
    assert delete_response.status_code == 200
    assert delete_response.json()["message"] == f"Unregistered {email} from {activity_name}"

    activities = client.get("/activities").json()
    assert email not in activities[activity_name]["participants"]


def test_unregister_missing_participant_returns_404():
    activity_name = "Gym Class"
    email = "missing@student.mergington.edu"

    response = client.delete(f"/activities/{activity_name}/signup", params={"email": email})
    assert response.status_code == 404
    assert response.json()["detail"] == "Participant not found"
