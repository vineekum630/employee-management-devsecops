import pytest
from fastapi.testclient import TestClient


def employee_payload(email: str = "ada@example.com") -> dict[str, str]:
    return {
        "first_name": "Ada",
        "last_name": "Lovelace",
        "email": email,
        "department": "Engineering",
        "job_title": "Analyst",
    }


def test_health_endpoints(client: TestClient) -> None:
    live_response = client.get("/health/live")
    ready_response = client.get("/health")

    assert live_response.status_code == 200
    assert live_response.json() == {"status": "alive"}
    assert ready_response.status_code == 200
    assert ready_response.json() == {"status": "ready"}


def test_employee_crud_flow(client: TestClient) -> None:
    create_response = client.post(
        "/api/v1/employees", json=employee_payload("ADA@EXAMPLE.COM")
    )

    assert create_response.status_code == 201
    employee = create_response.json()
    assert employee["email"] == "ada@example.com"

    employee_id = employee["id"]
    list_response = client.get("/api/v1/employees")
    assert list_response.status_code == 200
    assert [item["id"] for item in list_response.json()] == [employee_id]

    update_response = client.patch(
        f"/api/v1/employees/{employee_id}",
        json={"first_name": "Augusta"},
    )
    assert update_response.status_code == 200
    assert update_response.json()["first_name"] == "Augusta"

    delete_response = client.delete(f"/api/v1/employees/{employee_id}")
    assert delete_response.status_code == 204
    assert client.get(f"/api/v1/employees/{employee_id}").status_code == 404


def test_duplicate_email_returns_conflict(client: TestClient) -> None:
    first_response = client.post(
        "/api/v1/employees", json=employee_payload("ada@example.com")
    )
    duplicate_response = client.post(
        "/api/v1/employees", json=employee_payload("ADA@EXAMPLE.COM")
    )

    assert first_response.status_code == 201
    assert duplicate_response.status_code == 409
    assert duplicate_response.json()["detail"] == (
        "An employee with this email already exists."
    )


@pytest.mark.parametrize(
    "payload",
    [
        employee_payload("not-an-email"),
        {**employee_payload(), "first_name": "   "},
    ],
)
def test_invalid_employee_input_returns_validation_error(
    client: TestClient, payload: dict[str, str]
) -> None:
    response = client.post("/api/v1/employees", json=payload)

    assert response.status_code == 422


def test_update_rejects_null_required_fields(client: TestClient) -> None:
    employee = client.post(
        "/api/v1/employees", json=employee_payload()
    ).json()

    response = client.patch(
        f"/api/v1/employees/{employee['id']}",
        json={"first_name": None},
    )

    assert response.status_code == 422
