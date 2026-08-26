"""导入模拟数据，并通过公开页面接口验证查询结果。"""

import argparse
import os
import sys
from datetime import datetime, timezone
from typing import Any, cast
from uuid import uuid4

import httpx


def find_by(items: list[dict[str, Any]], field: str, value: str) -> dict[str, Any]:
    return next(item for item in items if item[field] == value)


class ApiVerifier:
    def __init__(self, base_url: str, admin_token: str) -> None:
        self.client = httpx.Client(
            base_url=base_url.rstrip("/"),
            timeout=15,
            trust_env=False,
        )
        self.admin_headers = {"Authorization": f"Bearer {admin_token}"}
        self.run_id = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S") + uuid4().hex[:6]
        self.names = {
            "dataset": f"示例数据集-{self.run_id}",
            "metric": f"示例准确率-{self.run_id}",
            "tool": f"示例测评工具-{self.run_id}",
            "scenario_high": f"Example-Scenario-High-{self.run_id}",
            "scenario_low": f"Example-Scenario-Low-{self.run_id}",
            "capability_task": f"示例能力任务-{self.run_id}",
            "model_high": f"Example-Model-High-{self.run_id}",
            "model_low": f"Example-Model-Low-{self.run_id}",
        }
        self.home_resource_ids: dict[str, int] = {}
        self.ranking_ids: dict[str, int] = {}

    def close(self) -> None:
        self.client.close()

    def request(
        self,
        method: str,
        path: str,
        *,
        json: dict[str, Any] | None = None,
        params: dict[str, str | int] | None = None,
        admin: bool = False,
    ) -> dict[str, Any]:
        headers = dict(self.admin_headers) if admin else {}
        if admin and method != "GET":
            headers["Idempotency-Key"] = f"example-{uuid4()}"
        response = self.client.request(
            method, path, json=json, params=params, headers=headers
        )
        response.raise_for_status()
        payload = response.json()
        if payload.get("code") != 0:
            raise RuntimeError(f"{method} {path} 业务失败：{payload}")
        return cast(dict[str, Any], payload["data"])

    def import_mock_data(self) -> None:
        print("1/4 导入首页模拟数据")
        dataset_result = self.request(
            "POST",
            "/backend/v2/datasets",
            admin=True,
            json={
                "items": [
                    {
                        "name": self.names["dataset"],
                        "description": "接口示例自动导入的数据集",
                        "gitlabAddress": "https://gitlab.example.com/bankbench/example-dataset",
                    }
                ]
            },
        )
        self.home_resource_ids["datasets"] = dataset_result["ids"][0]
        metric_result = self.request(
            "POST",
            "/backend/v2/metrics",
            admin=True,
            json={
                "items": [
                    {
                        "name": self.names["metric"],
                        "description": "接口示例自动导入的指标",
                    }
                ]
            },
        )
        self.home_resource_ids["metrics"] = metric_result["ids"][0]
        tool_result = self.request(
            "POST",
            "/backend/v2/tools",
            admin=True,
            json={
                "items": [
                    {
                        "name": self.names["tool"],
                        "description": "接口示例自动导入的测评工具",
                        "gitlabAddress": "https://gitlab.example.com/bankbench/example-tool",
                    }
                ]
            },
        )
        self.home_resource_ids["tools"] = tool_result["ids"][0]

        print("2/4 导入场景榜单模拟数据")
        scenario_result = self.request(
            "POST",
            "/backend/v2/scenarios/rankings",
            params={"scenarioCode": "private-wealth-opc"},
            admin=True,
            json={
                "items": [
                    {
                        "modelName": self.names["scenario_low"],
                        "answersAccuracy": 0.81,
                        "skillsScheduleAccuracy": 0.80,
                        "taskCompletionRate": 0.83,
                        "firstTokenLatency": 420,
                        "e2eLatency": 2500,
                        "tokenConsumption": 3200,
                        "modelStability": 0.95,
                        "systemStability": 0.97,
                    },
                    {
                        "modelName": self.names["scenario_high"],
                        "answersAccuracy": 0.93,
                        "skillsScheduleAccuracy": 0.91,
                        "taskCompletionRate": 0.92,
                        "firstTokenLatency": 350,
                        "e2eLatency": 2100,
                        "tokenConsumption": 3000,
                        "modelStability": 0.98,
                        "systemStability": 0.99,
                    },
                ]
            },
        )
        self.ranking_ids["scenario"] = scenario_result["ids"][0]

        print("3/4 导入能力榜单模拟数据")
        capability_result = self.request(
            "POST",
            "/backend/v2/capabilities/rankings",
            params={"capabilityCode": "llm-router"},
            admin=True,
            json={
                "items": [
                    {
                        "taskName": self.names["capability_task"],
                        "version": "baseline",
                        "acc": 0.70,
                        "f1Score": 0.72,
                        "pgr": 0.68,
                        "cpt": 6.2,
                        "crp": 0.30,
                    },
                    {
                        "taskName": self.names["capability_task"],
                        "version": "optimized",
                        "acc": 0.91,
                        "f1Score": 0.92,
                        "pgr": 0.88,
                        "cpt": 5.1,
                        "crp": 0.25,
                    },
                ]
            },
        )
        self.ranking_ids["capability"] = capability_result["ids"][0]

        print("4/4 导入任务模型榜单模拟数据")
        model_result = self.request(
            "POST",
            "/backend/v2/models/tasks/rankings",
            params={"taskCode": "collection"},
            admin=True,
            json={
                "items": [
                    {
                        "modelName": self.names["model_low"],
                        "score": 0.82,
                        "latency": 720,
                    },
                    {
                        "modelName": self.names["model_high"],
                        "score": 0.95,
                        "latency": 650,
                    },
                ]
            },
        )
        self.ranking_ids["model"] = model_result["ids"][0]

    def verify_public_queries(self) -> None:
        print("验证 GET /backend/v1/overview")
        overview = self.request("GET", "/backend/v1/overview")
        assert self.names["dataset"] in {
            item["name"] for item in overview["datasets"]["items"]
        }
        assert self.names["metric"] in {
            item["name"] for item in overview["metrics"]["items"]
        }
        assert self.names["tool"] in {item["name"] for item in overview["tools"]["items"]}

        print("验证 GET /backend/v1/scenarios 及准确率排序")
        scenarios = self.request("GET", "/backend/v1/scenarios")["scenarios"]
        scenario = find_by(scenarios, "scenarioCode", "private-wealth-opc")
        scenario_names = [item["modelName"] for item in scenario["rankings"]]
        assert scenario_names.index(self.names["scenario_high"]) < scenario_names.index(
            self.names["scenario_low"]
        )
        assert all("rank" not in item for item in scenario["rankings"])

        print("验证 GET /backend/v1/capabilities 及能力指标排序")
        capabilities = self.request("GET", "/backend/v1/capabilities")["capabilities"]
        capability = find_by(capabilities, "capabilityCode", "llm-router")
        matching = [
            item
            for item in capability["rankings"]
            if item["taskName"] == self.names["capability_task"]
        ]
        assert [item["version"] for item in matching] == ["optimized", "baseline"]

        print("验证模型任务列表和催收模型榜单排序")
        tasks = self.request("GET", "/backend/v1/models/task_list")["tasks"]
        assert any(item["taskCode"] == "collection" for item in tasks)
        rankings = self.request("GET", "/backend/v1/models?task=collection")["rankings"]
        model_names = [item["modelName"] for item in rankings]
        assert model_names.index(self.names["model_high"]) < model_names.index(
            self.names["model_low"]
        )
        assert all("rank" not in item for item in rankings)

    def verify_home_resource_deletions(self) -> None:
        print("验证数据集、指标和工具删除接口的 id 查询参数")
        for resource in ("datasets", "metrics", "tools"):
            result = self.request(
                "DELETE",
                f"/backend/v2/{resource}",
                params={"id": self.home_resource_ids[resource]},
                admin=True,
            )
            assert result["deletedId"] == self.home_resource_ids[resource]

        overview = self.request("GET", "/backend/v1/overview")
        assert self.names["dataset"] not in {
            item["name"] for item in overview["datasets"]["items"]
        }
        assert self.names["metric"] not in {
            item["name"] for item in overview["metrics"]["items"]
        }
        assert self.names["tool"] not in {
            item["name"] for item in overview["tools"]["items"]
        }

    def verify_ranking_deletions(self) -> None:
        print("验证三个榜单删除接口的查询参数")
        self.request(
            "DELETE",
            "/backend/v2/scenarios/rankings",
            params={
                "scenarioCode": "private-wealth-opc",
                "id": self.ranking_ids["scenario"],
            },
            admin=True,
        )
        self.request(
            "DELETE",
            "/backend/v2/capabilities/rankings",
            params={
                "capabilityCode": "llm-router",
                "id": self.ranking_ids["capability"],
            },
            admin=True,
        )
        self.request(
            "DELETE",
            "/backend/v2/models/tasks/rankings",
            params={"taskCode": "collection", "id": self.ranking_ids["model"]},
            admin=True,
        )

        scenarios = self.request("GET", "/backend/v1/scenarios")["scenarios"]
        scenario = find_by(scenarios, "scenarioCode", "private-wealth-opc")
        assert self.names["scenario_low"] not in {
            item["modelName"] for item in scenario["rankings"]
        }

        capabilities = self.request("GET", "/backend/v1/capabilities")["capabilities"]
        capability = find_by(capabilities, "capabilityCode", "llm-router")
        assert not any(
            item["taskName"] == self.names["capability_task"]
            and item["version"] == "baseline"
            for item in capability["rankings"]
        )

        rankings = self.request("GET", "/backend/v1/models?task=collection")["rankings"]
        assert self.names["model_low"] not in {
            item["modelName"] for item in rankings
        }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--base-url",
        default=os.getenv("BANKBENCH_BASE_URL", "http://127.0.0.1:8080"),
    )
    parser.add_argument(
        "--admin-token",
        default=os.getenv("ADMIN_STATIC_TOKEN"),
        help="超级管理员 Token，也可通过 ADMIN_STATIC_TOKEN 环境变量提供",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if not args.admin_token:
        print("缺少管理员 Token：请设置 ADMIN_STATIC_TOKEN 或 --admin-token", file=sys.stderr)
        return 2

    verifier = ApiVerifier(args.base_url, args.admin_token)
    try:
        verifier.import_mock_data()
        verifier.verify_public_queries()
        verifier.verify_home_resource_deletions()
        verifier.verify_ranking_deletions()
    finally:
        verifier.close()
    print(f"示例验证全部通过，运行标识：{verifier.run_id}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
