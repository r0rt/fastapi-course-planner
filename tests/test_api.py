"""API tests using TestClient."""

from fastapi.testclient import TestClient


def test_health(client: TestClient) -> None:
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_register_and_login(client: TestClient) -> None:
    r = client.post(
        "/api/v1/auth/register",
        json={
            "email": "a@b.com",
            "password": "secret12",
            "full_name": "A",
        },
    )
    assert r.status_code == 201
    r2 = client.post("/api/v1/auth/login", json={"email": "a@b.com", "password": "secret12"})
    assert r2.status_code == 200
    assert "access_token" in r2.json()


def test_me_requires_auth(client: TestClient) -> None:
    res = client.get("/api/v1/users/me")
    assert res.status_code == 401


def test_me_with_token(client: TestClient, auth_headers: dict[str, str]) -> None:
    res = client.get("/api/v1/users/me", headers=auth_headers)
    assert res.status_code == 200
    body = res.json()
    assert body["email"] == "student@example.com"


def test_course_crud(client: TestClient) -> None:
    r = client.post(
        "/api/v1/courses",
        json={"title": "Algorithms", "credits": 6, "default_value": 10},
    )
    assert r.status_code == 201
    cid = r.json()["id"]
    g = client.get(f"/api/v1/courses/{cid}")
    assert g.json()["title"] == "Algorithms"
    u = client.put(f"/api/v1/courses/{cid}", json={"title": "Advanced Algorithms"})
    assert u.status_code == 200
    assert u.json()["title"] == "Advanced Algorithms"
    d = client.delete(f"/api/v1/courses/{cid}")
    assert d.status_code == 204


def test_enrollment_flow(client: TestClient, auth_headers: dict[str, str]) -> None:
    c = client.post(
        "/api/v1/courses",
        json={"title": "DB Systems", "credits": 4, "default_value": 8},
    )
    course_id = c.json()["id"]
    e = client.post(
        "/api/v1/enrollments/me",
        json={"course_id": course_id, "status": "active"},
        headers=auth_headers,
    )
    assert e.status_code == 201
    eid = e.json()["id"]
    lst = client.get("/api/v1/enrollments/me", headers=auth_headers)
    assert len(lst.json()) == 1
    up = client.put(
        f"/api/v1/enrollments/me/{eid}",
        json={"status": "completed"},
        headers=auth_headers,
    )
    assert up.json()["status"] == "completed"
    dl = client.delete(f"/api/v1/enrollments/me/{eid}", headers=auth_headers)
    assert dl.status_code == 204


def test_optimal_plan_knapsack(client: TestClient, auth_headers: dict[str, str]) -> None:
    ids = []
    for title, cred, val in [("A", 3, 4), ("B", 4, 5), ("C", 5, 7)]:
        r = client.post(
            "/api/v1/courses",
            json={"title": title, "credits": cred, "default_value": val},
        )
        ids.append(r.json()["id"])
    res = client.post(
        "/api/v1/plan/optimal-courses",
        headers=auth_headers,
        json={
            "max_credits": 7,
            "candidates": [{"course_id": ids[0]}, {"course_id": ids[1]}, {"course_id": ids[2]}],
        },
    )
    assert res.status_code == 200
    data = res.json()
    assert data["total_credits"] <= 7
    assert set(data["selected_course_ids"]) <= set(ids)
    assert data["total_value"] >= 0
