import sqlite3
from collections.abc import Generator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app

ADMIN_HEADERS = {"Authorization": "Bearer test-secret"}


@pytest.fixture
def client(tmp_path: Path) -> Generator[TestClient, None, None]:
    database_path = tmp_path / "bankbench.db"
    schema = Path(__file__).parents[1] / "schema-sqlite.sql"
    connection = sqlite3.connect(database_path)
    connection.executescript(schema.read_text(encoding="utf-8"))
    connection.close()

    settings = Settings(
        app_env="test",
        database_url=f"sqlite+pysqlite:///{database_path.as_posix()}",
        admin_static_token="test-secret",
    )
    with TestClient(create_app(settings)) as test_client:
        yield test_client


def test_health_and_initial_public_data(client: TestClient) -> None:
    assert client.get("/health/live").json() == {"status": "UP"}
    assert client.get("/health/ready").json() == {"status": "UP"}

    overview = client.get("/backend/v1/overview")
    assert overview.status_code == 200
    assert overview.json()["data"]["platformName"] == "BankBench"

    scenarios = client.get("/backend/v1/scenarios").json()["data"]["scenarios"]
    assert [item["scenarioName"] for item in scenarios] == ["私财OPC", "我的助理", "表哥表姐"]

    capabilities = client.get("/backend/v1/capabilities").json()["data"]["capabilities"]
    assert len(capabilities) == 8

    tasks = client.get("/backend/v1/models/task_list").json()["data"]["tasks"]
    assert [item["taskCode"] for item in tasks] == ["collection", "quick-service"]


def test_admin_auth_is_required(client: TestClient) -> None:
    denied = client.post("/backend/v2/metrics", json={"items": [{"name": "准确率"}]})
    assert denied.status_code == 401


@pytest.mark.parametrize(
    ("resource", "overview_key", "item"),
    [
        (
            "datasets",
            "datasets",
            {
                "name": "测试数据集",
                "description": "用于验证软删除",
                "gitlabAddress": "https://gitlab.example.com/test-dataset",
            },
        ),
        (
            "metrics",
            "metrics",
            {"name": "准确率", "description": "回答正确比例"},
        ),
        (
            "tools",
            "tools",
            {
                "name": "测试工具",
                "description": "用于验证软删除",
                "gitlabAddress": "https://gitlab.example.com/test-tool",
            },
        ),
    ],
)
def test_home_resource_add_and_soft_delete_with_query_id(
    client: TestClient,
    resource: str,
    overview_key: str,
    item: dict[str, str],
) -> None:
    created = client.post(
        f"/backend/v2/{resource}",
        headers={**ADMIN_HEADERS, "Idempotency-Key": f"{resource}-1"},
        json={"items": [item]},
    )
    assert created.status_code == 200
    record_id = created.json()["data"]["ids"][0]

    overview_items = client.get("/backend/v1/overview").json()["data"][overview_key]["items"]
    assert item["name"] in {overview_item["name"] for overview_item in overview_items}

    deleted = client.delete(
        f"/backend/v2/{resource}",
        params={"id": record_id},
        headers=ADMIN_HEADERS,
    )
    assert deleted.status_code == 200
    assert deleted.json()["data"]["deletedId"] == record_id

    overview_items = client.get("/backend/v1/overview").json()["data"][overview_key]["items"]
    assert item["name"] not in {overview_item["name"] for overview_item in overview_items}


@pytest.mark.parametrize("resource", ["datasets", "metrics", "tools"])
def test_home_resource_delete_requires_query_id_and_rejects_legacy_path(
    client: TestClient, resource: str
) -> None:
    missing_id = client.delete(f"/backend/v2/{resource}", headers=ADMIN_HEADERS)
    assert missing_id.status_code == 400
    assert missing_id.json()["code"] == 40001
    assert "query" in missing_id.json()["message"]
    assert "id" in missing_id.json()["message"]

    legacy = client.delete(f"/backend/v2/{resource}/1", headers=ADMIN_HEADERS)
    assert legacy.status_code == 404


def test_scenario_rankings_are_sorted_without_rank_field(client: TestClient) -> None:
    response = client.post(
        "/backend/v2/scenarios/rankings",
        params={"scenarioCode": "private-wealth-opc"},
        headers=ADMIN_HEADERS,
        json={
            "items": [
                {"modelName": "KIMI", "answersAccuracy": 0.81, "e2eLatency": 100},
                {"modelName": "GLM", "answersAccuracy": 0.92, "e2eLatency": 200},
            ]
        },
    )
    assert response.status_code == 200
    kimi_id = response.json()["data"]["ids"][0]

    scenarios = client.get("/backend/v1/scenarios").json()["data"]["scenarios"]
    rankings = scenarios[0]["rankings"]
    assert [row["modelName"] for row in rankings] == ["GLM", "KIMI"]
    assert "rank" not in rankings[0]

    deleted = client.delete(
        "/backend/v2/scenarios/rankings",
        params={"scenarioCode": "private-wealth-opc", "id": kimi_id},
        headers=ADMIN_HEADERS,
    )
    assert deleted.status_code == 200
    assert deleted.json()["data"]["deletedId"] == kimi_id
    rankings = client.get("/backend/v1/scenarios").json()["data"]["scenarios"][0]["rankings"]
    assert [row["modelName"] for row in rankings] == ["GLM"]


def test_capability_and_model_task_rankings(client: TestClient) -> None:
    capability = client.post(
        "/backend/v2/capabilities/rankings",
        params={"capabilityCode": "llm-router"},
        headers=ADMIN_HEADERS,
        json={
            "items": [
                {"taskName": "我的助理", "version": "baseline", "acc": 0.65},
                {"taskName": "我的助理", "version": "new_one", "acc": 0.89},
            ]
        },
    )
    assert capability.status_code == 200
    baseline_id = capability.json()["data"]["ids"][0]
    llm_router = client.get("/backend/v1/capabilities").json()["data"]["capabilities"][0]
    assert [row["version"] for row in llm_router["rankings"]] == ["new_one", "baseline"]

    deleted_capability = client.delete(
        "/backend/v2/capabilities/rankings",
        params={"capabilityCode": "llm-router", "id": baseline_id},
        headers=ADMIN_HEADERS,
    )
    assert deleted_capability.status_code == 200
    llm_router = client.get("/backend/v1/capabilities").json()["data"]["capabilities"][0]
    assert [row["version"] for row in llm_router["rankings"]] == ["new_one"]

    models = client.post(
        "/backend/v2/models/tasks/rankings",
        params={"taskCode": "collection"},
        headers=ADMIN_HEADERS,
        json={
            "items": [
                {"modelName": "KIMI", "score": 0.88, "latency": 500},
                {"modelName": "GLM", "score": 0.93, "latency": 600},
            ]
        },
    )
    assert models.status_code == 200
    kimi_id = models.json()["data"]["ids"][0]
    rankings = client.get("/backend/v1/models?task=collection").json()["data"]["rankings"]
    assert [row["modelName"] for row in rankings] == ["GLM", "KIMI"]

    deleted_model = client.delete(
        "/backend/v2/models/tasks/rankings",
        params={"taskCode": "collection", "id": kimi_id},
        headers=ADMIN_HEADERS,
    )
    assert deleted_model.status_code == 200
    rankings = client.get("/backend/v1/models?task=collection").json()["data"]["rankings"]
    assert [row["modelName"] for row in rankings] == ["GLM"]


def test_ranking_reference_parameters_are_required_queries(client: TestClient) -> None:
    response = client.post(
        "/backend/v2/scenarios/rankings",
        headers=ADMIN_HEADERS,
        json={"items": [{"modelName": "GLM"}]},
    )
    assert response.status_code == 400
    assert response.json()["code"] == 40001
    assert "query" in response.json()["message"]
    assert "scenarioCode" in response.json()["message"]

    legacy = client.post(
        "/backend/v2/scenarios/private-wealth-opc/rankings",
        headers=ADMIN_HEADERS,
        json={"items": [{"modelName": "GLM"}]},
    )
    assert legacy.status_code == 404


def test_expand_scenario_and_model_task(client: TestClient) -> None:
    scenario = client.post(
        "/backend/v2/scenarios",
        headers=ADMIN_HEADERS,
        json={"scenarioCode": "credit-card", "scenarioName": "信用卡"},
    )
    assert scenario.status_code == 200
    assert scenario.json()["data"]["tableCreated"] is True

    task = client.post(
        "/backend/v2/models/tasks",
        headers=ADMIN_HEADERS,
        json={"taskCode": "wealth-advice", "taskName": "财富咨询"},
    )
    assert task.status_code == 200
    assert task.json()["data"]["tableCreated"] is True

    task_codes = [
        item["taskCode"]
        for item in client.get("/backend/v1/models/task_list").json()["data"]["tasks"]
    ]
    assert "wealth-advice" in task_codes
