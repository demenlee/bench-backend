from collections.abc import Generator
from datetime import datetime, timezone
from typing import Annotated, Any

from fastapi import APIRouter, Depends, Header, Query, Request
from sqlalchemy import MetaData, Table
from sqlalchemy.orm import Session

from app import tables
from app.auth import AdminAuthenticator, AuthorizationError
from app.database import Database
from app.schemas import (
    Batch,
    DatasetIn,
    MetricIn,
    ModelTaskCreate,
    ModelTaskRankingIn,
    RawBatch,
    ScenarioCreate,
    ScenarioRankingIn,
    ToolIn,
)
from app.service import AdminService, AppError, QueryService, reflect_table

public_router = APIRouter(prefix="/backend/v1", tags=["公开查询"])
admin_router = APIRouter(prefix="/backend/v2", tags=["内部管理"])


def get_session(request: Request) -> Generator[Session, None, None]:
    database: Database = request.app.state.database
    yield from database.session()


SessionDependency = Annotated[Session, Depends(get_session)]


def require_super_admin(
    request: Request,
    authorization: Annotated[str | None, Header()] = None,
) -> str:
    if not authorization or not authorization.startswith("Bearer "):
        raise AppError(401, 40101, "缺少有效的管理员访问令牌")
    token = authorization.removeprefix("Bearer ").strip()
    authenticator: AdminAuthenticator = request.app.state.authenticator
    try:
        return authenticator.authenticate(token)
    except AuthorizationError as exc:
        raise AppError(403, 40301, "非超级管理员，无权操作") from exc


OperatorDependency = Annotated[str, Depends(require_super_admin)]


def success(request: Request, data: Any) -> dict[str, Any]:
    return {
        "code": 0,
        "message": "success",
        "data": data,
        "requestId": request.state.request_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


def query_service(request: Request, session: Session) -> QueryService:
    return QueryService(session, request.app.state.database.engine)


def admin_service(
    request: Request,
    session: Session,
    operator_id: str,
    idempotency_key: str | None,
) -> AdminService:
    return AdminService(
        session,
        request.app.state.database.engine,
        request.state.request_id,
        operator_id,
        idempotency_key,
    )


@public_router.get("/overview")
def get_overview(request: Request, session: SessionDependency) -> dict[str, Any]:
    return success(request, query_service(request, session).overview())


@public_router.get("/scenarios")
def get_scenarios(request: Request, session: SessionDependency) -> dict[str, Any]:
    return success(request, query_service(request, session).scenarios())


@public_router.get("/capabilities")
def get_capabilities(request: Request, session: SessionDependency) -> dict[str, Any]:
    return success(request, query_service(request, session).capabilities())


@public_router.get("/models/task_list")
def get_model_task_list(request: Request, session: SessionDependency) -> dict[str, Any]:
    return success(request, query_service(request, session).task_list())


@public_router.get("/models")
def get_model_rankings(
    request: Request,
    session: SessionDependency,
    task: str,
) -> dict[str, Any]:
    return success(request, query_service(request, session).model_rankings(task))


def _admin(
    request: Request,
    session: Session,
    operator_id: str,
    idempotency_key: str | None,
) -> AdminService:
    return admin_service(request, session, operator_id, idempotency_key)


IdempotencyHeader = Annotated[str | None, Header(alias="Idempotency-Key")]
ScenarioCodeQuery = Annotated[str, Query(alias="scenarioCode")]
CapabilityCodeQuery = Annotated[str, Query(alias="capabilityCode")]
TaskCodeQuery = Annotated[str, Query(alias="taskCode")]
RecordIdQuery = Annotated[int, Query(alias="id", ge=1)]


@admin_router.post("/datasets")
def add_datasets(
    request: Request,
    body: Batch[DatasetIn],
    session: SessionDependency,
    operator: OperatorDependency,
    idempotency_key: IdempotencyHeader = None,
) -> dict[str, Any]:
    data = _admin(request, session, operator, idempotency_key).insert_batch(
        tables.datasets, body.items, "dataset"
    )
    return success(request, data)


@admin_router.delete("/datasets")
def delete_dataset(
    record_id: RecordIdQuery,
    request: Request,
    session: SessionDependency,
    operator: OperatorDependency,
) -> dict[str, Any]:
    data = _admin(request, session, operator, None).soft_delete(
        tables.datasets, record_id, "dataset"
    )
    return success(request, data)


@admin_router.post("/metrics")
def add_metrics(
    request: Request,
    body: Batch[MetricIn],
    session: SessionDependency,
    operator: OperatorDependency,
    idempotency_key: IdempotencyHeader = None,
) -> dict[str, Any]:
    data = _admin(request, session, operator, idempotency_key).insert_batch(
        tables.metrics, body.items, "metric"
    )
    return success(request, data)


@admin_router.delete("/metrics")
def delete_metric(
    record_id: RecordIdQuery,
    request: Request,
    session: SessionDependency,
    operator: OperatorDependency,
) -> dict[str, Any]:
    return success(
        request,
        _admin(request, session, operator, None).soft_delete(
            tables.metrics, record_id, "metric"
        ),
    )


@admin_router.post("/tools")
def add_tools(
    request: Request,
    body: Batch[ToolIn],
    session: SessionDependency,
    operator: OperatorDependency,
    idempotency_key: IdempotencyHeader = None,
) -> dict[str, Any]:
    data = _admin(request, session, operator, idempotency_key).insert_batch(
        tables.evaluation_tools, body.items, "tool"
    )
    return success(request, data)


@admin_router.delete("/tools")
def delete_tool(
    record_id: RecordIdQuery,
    request: Request,
    session: SessionDependency,
    operator: OperatorDependency,
) -> dict[str, Any]:
    return success(
        request,
        _admin(request, session, operator, None).soft_delete(
            tables.evaluation_tools, record_id, "tool"
        ),
    )


@admin_router.post("/scenarios")
def create_scenario(
    request: Request,
    body: ScenarioCreate,
    session: SessionDependency,
    operator: OperatorDependency,
    idempotency_key: IdempotencyHeader = None,
) -> dict[str, Any]:
    data = _admin(request, session, operator, idempotency_key).create_scenario(
        body.scenarioCode, body.scenarioName
    )
    return success(request, data)


@admin_router.post("/scenarios/rankings")
def add_scenario_rankings(
    scenario_code: ScenarioCodeQuery,
    request: Request,
    body: Batch[ScenarioRankingIn],
    session: SessionDependency,
    operator: OperatorDependency,
    idempotency_key: IdempotencyHeader = None,
) -> dict[str, Any]:
    data = _admin(request, session, operator, idempotency_key).scenario_batch(
        scenario_code, body.items
    )
    return success(request, data)


@admin_router.delete("/scenarios/rankings")
def delete_scenario_ranking(
    scenario_code: ScenarioCodeQuery,
    record_id: RecordIdQuery,
    request: Request,
    session: SessionDependency,
    operator: OperatorDependency,
) -> dict[str, Any]:
    service = _admin(request, session, operator, None)
    definition = service._definition(
        tables.scenario_definitions,
        tables.scenario_definitions.c.scenario_code,
        scenario_code,
    )
    table = reflect_table(request.app.state.database.engine, definition["table_name"])
    return success(
        request,
        service.soft_delete(table, record_id, "scenario_ranking", scenario_code),
    )


@admin_router.post("/capabilities/rankings")
def add_capability_rankings(
    capability_code: CapabilityCodeQuery,
    request: Request,
    body: RawBatch,
    session: SessionDependency,
    operator: OperatorDependency,
    idempotency_key: IdempotencyHeader = None,
) -> dict[str, Any]:
    data = _admin(request, session, operator, idempotency_key).capability_batch(
        capability_code, body.items
    )
    return success(request, data)


@admin_router.delete("/capabilities/rankings")
def delete_capability_ranking(
    capability_code: CapabilityCodeQuery,
    record_id: RecordIdQuery,
    request: Request,
    session: SessionDependency,
    operator: OperatorDependency,
) -> dict[str, Any]:
    service = _admin(request, session, operator, None)
    definition = service._definition(
        tables.capability_definitions,
        tables.capability_definitions.c.capability_code,
        capability_code,
    )
    table = Table(
        definition["table_name"],
        MetaData(),
        autoload_with=request.app.state.database.engine,
    )
    return success(
        request,
        service.soft_delete(table, record_id, "capability_ranking", capability_code),
    )


@admin_router.post("/models/tasks")
def create_model_task(
    request: Request,
    body: ModelTaskCreate,
    session: SessionDependency,
    operator: OperatorDependency,
    idempotency_key: IdempotencyHeader = None,
) -> dict[str, Any]:
    data = _admin(request, session, operator, idempotency_key).create_model_task(
        body.taskCode, body.taskName
    )
    return success(request, data)


@admin_router.post("/models/tasks/rankings")
def add_model_task_rankings(
    task_code: TaskCodeQuery,
    request: Request,
    body: Batch[ModelTaskRankingIn],
    session: SessionDependency,
    operator: OperatorDependency,
    idempotency_key: IdempotencyHeader = None,
) -> dict[str, Any]:
    data = _admin(request, session, operator, idempotency_key).model_task_batch(
        task_code, body.items
    )
    return success(request, data)


@admin_router.delete("/models/tasks/rankings")
def delete_model_task_ranking(
    task_code: TaskCodeQuery,
    record_id: RecordIdQuery,
    request: Request,
    session: SessionDependency,
    operator: OperatorDependency,
) -> dict[str, Any]:
    service = _admin(request, session, operator, None)
    definition = service._definition(
        tables.model_task_definitions,
        tables.model_task_definitions.c.task_code,
        task_code,
    )
    table = reflect_table(request.app.state.database.engine, definition["table_name"])
    return success(
        request,
        service.soft_delete(table, record_id, "model_task_ranking", task_code),
    )
