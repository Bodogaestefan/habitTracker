from datetime import date, timedelta


def test_create_habit(client):
    response = client.post("/habits", json={"name": "Read", "description": "20 min/day"})
    assert response.status_code == 201
    body = response.json()
    assert body["name"] == "Read"
    assert body["current_streak"] == 0


def test_get_missing_habit_returns_404(client):
    response = client.get("/habits/999")
    assert response.status_code == 404


def test_list_habits_empty(client):
    response = client.get("/habits")
    assert response.status_code == 200
    assert response.json() == []


def test_log_completion_and_duplicate_rejected(client):
    habit = client.post("/habits", json={"name": "Exercise"}).json()
    habit_id = habit["id"]

    today = date.today().isoformat()
    first = client.post(f"/habits/{habit_id}/logs", json={"completed_on": today})
    assert first.status_code == 201

    duplicate = client.post(f"/habits/{habit_id}/logs", json={"completed_on": today})
    assert duplicate.status_code == 409


def test_current_streak_counts_consecutive_days(client):
    habit = client.post("/habits", json={"name": "Meditate"}).json()
    habit_id = habit["id"]

    today = date.today()
    for offset in range(3):
        day = (today - timedelta(days=offset)).isoformat()
        client.post(f"/habits/{habit_id}/logs", json={"completed_on": day})

    response = client.get(f"/habits/{habit_id}")
    assert response.json()["current_streak"] == 3


def test_delete_habit(client):
    habit = client.post("/habits", json={"name": "Temp"}).json()
    habit_id = habit["id"]

    delete_response = client.delete(f"/habits/{habit_id}")
    assert delete_response.status_code == 204

    get_response = client.get(f"/habits/{habit_id}")
    assert get_response.status_code == 404
