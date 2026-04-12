import uuid

from fastapi.testclient import TestClient
from sqlmodel import Session

from app.core.config import settings
from tests.utils.utils import random_lower_string


def create_random_use_case(client: TestClient, token_headers: dict) -> dict:
    data = {
        "title": random_lower_string(),
        "business_problem": "Test business problem",
        "feasibility_score": 4,
        "value_score": 4,
        "data_readiness_score": 3,
        "risk_score": 2,
        "strategic_fit_score": 4,
    }
    response = client.post(
        f"{settings.API_V1_STR}/use-cases/",
        headers=token_headers,
        json=data,
    )
    assert response.status_code == 200
    return response.json()


def test_create_use_case(
    client: TestClient, superuser_token_headers: dict[str, str]
) -> None:
    data = {
        "title": "Test AI Use Case",
        "business_problem": "Manual process needs automation",
        "feasibility_score": 4,
        "value_score": 5,
        "data_readiness_score": 3,
        "risk_score": 2,
        "strategic_fit_score": 4,
    }
    response = client.post(
        f"{settings.API_V1_STR}/use-cases/",
        headers=superuser_token_headers,
        json=data,
    )
    assert response.status_code == 200
    content = response.json()
    assert content["title"] == data["title"]
    assert content["status"] == "draft"
    assert "id" in content


def test_read_use_case(
    client: TestClient, superuser_token_headers: dict[str, str]
) -> None:
    uc = create_random_use_case(client, superuser_token_headers)
    response = client.get(
        f"{settings.API_V1_STR}/use-cases/{uc['id']}",
        headers=superuser_token_headers,
    )
    assert response.status_code == 200
    content = response.json()
    assert content["id"] == uc["id"]


def test_read_use_case_not_found(
    client: TestClient, superuser_token_headers: dict[str, str]
) -> None:
    response = client.get(
        f"{settings.API_V1_STR}/use-cases/{uuid.uuid4()}",
        headers=superuser_token_headers,
    )
    assert response.status_code == 404


def test_update_use_case(
    client: TestClient, superuser_token_headers: dict[str, str]
) -> None:
    uc = create_random_use_case(client, superuser_token_headers)
    data = {"title": "Updated Title", "domain": "Operations"}
    response = client.patch(
        f"{settings.API_V1_STR}/use-cases/{uc['id']}",
        headers=superuser_token_headers,
        json=data,
    )
    assert response.status_code == 200
    content = response.json()
    assert content["title"] == "Updated Title"
    assert content["domain"] == "Operations"


def test_score_use_case(
    client: TestClient, superuser_token_headers: dict[str, str]
) -> None:
    uc = create_random_use_case(client, superuser_token_headers)
    response = client.post(
        f"{settings.API_V1_STR}/use-cases/{uc['id']}/score",
        headers=superuser_token_headers,
    )
    assert response.status_code == 200
    content = response.json()
    assert "total_score" in content
    assert "recommendation" in content
    assert content["recommendation"] in ["pilot", "incubate", "defer"]
    assert "rationale" in content


def test_delete_use_case(
    client: TestClient, superuser_token_headers: dict[str, str]
) -> None:
    uc = create_random_use_case(client, superuser_token_headers)
    response = client.delete(
        f"{settings.API_V1_STR}/use-cases/{uc['id']}",
        headers=superuser_token_headers,
    )
    assert response.status_code == 200
    content = response.json()
    assert content["message"] == "Use case deleted successfully"


def test_portfolio_summary(
    client: TestClient, superuser_token_headers: dict[str, str]
) -> None:
    response = client.get(
        f"{settings.API_V1_STR}/use-cases/portfolio/summary",
        headers=superuser_token_headers,
    )
    assert response.status_code == 200
    content = response.json()
    assert "total" in content
    assert "pilot" in content
    assert "incubate" in content
    assert "defer" in content
