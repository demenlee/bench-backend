import re
from datetime import datetime, timezone
from decimal import Decimal
from typing import Any, cast
from uuid import uuid4

from pydantic import ValidationError
from sqlalchemy import MetaData, Table, and_, case, delete, func, insert, select, update
from sqlalchemy.engine import CursorResult, Engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import tables
from app.schemas import CAPABILITY_INPUT_MODELS


class AppError(Exception):
    def __init__(self, status_code: int, code: int, message: str) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.code = code
        self.message = message


def snake_to_camel(value: str) -> str:
    first, *rest = value.split("_")
    return first + "".join(part.capitalize() for part in rest)


def camel_to_snake(value: str) -> str:
    return re.sub(r"(?<!^)(?=[A-Z])", "_", value).lower()


def normalize_value(value: Any) -> Any:
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, datetime):
        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone.utc)
        return value.isoformat()
    return value


def row_to_api(row: Any, fields: tuple[str, ...]) -> dict[str, Any]:
    mapping = row._mapping
    return {snake_to_camel(field): normalize_value(mapping[field]) for field in fields}


def model_to_record(model: Any) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in model.model_dump().items():
        if value is not None:
            result[camel_to_snake(key)] = str(value) if key == "gitlabAddress" else value
    return result


def reflect_table(engine: Engine, table_name: str) -> Table:
    tables.validate_dynamic_table_name(table_name)
    return Table(table_name, MetaData(), autoload_with=engine)


def _nulls_last_desc(column: Any) -> tuple[Any, Any]:
    return case((column.is_(None), 1), else_=0), column.desc()


def _nulls_last_asc(column: Any) -> tuple[Any, Any]:
    return case((column.is_(None), 1), else_=0), column.asc()


class QueryService:
    def __init__(self, session: Session, engine: Engine) -> None:
        self.session = session
        self.engine = engine

    def overview(self) -> dict[str, Any]:
        platform_name = self.session.execute(
            select(tables.platform_config.c.platform_name).where(tables.platform_config.c.id == 1)
        ).scalar_one()

        def content(table: Table, with_url: bool) -> dict[str, Any]:
            rows = self.session.execute(
                select(table).where(table.c.deleted_at.is_(None)).order_by(table.c.id)
            ).all()
            fields: tuple[str, ...] = ("id", "name", "description")
            if with_url:
                fields += ("gitlab_address",)
            return {"total": len(rows), "items": [row_to_api(row, fields) for row in rows]}

        return {
            "platformName": platform_name,
            "datasets": content(tables.datasets, True),
            "metrics": content(tables.metrics, False),
            "tools": content(tables.evaluation_tools, True),
        }

    def scenarios(self) -> dict[str, Any]:
        definitions = self.session.execute(
            select(tables.scenario_definitions)
            .where(tables.scenario_definitions.c.status == "ACTIVE")
            .order_by(tables.scenario_definitions.c.display_order, tables.scenario_definitions.c.id)
        ).all()
        result = []
        fields = (
            "id",
            "model_name",
            "answers_accuracy",
            "skills_schedule_accuracy",
            "task_completion_rate",
            "first_token_latency",
            "e2e_latency",
            "token_consumption",
            "model_stability",
            "system_stability",
            "add_time",
        )
        for definition in definitions:
            item = definition._mapping
            table = reflect_table(self.engine, item["table_name"])
            rows = self.session.execute(
                select(*(table.c[field] for field in fields))
                .where(table.c.deleted_at.is_(None))
                .order_by(
                    *_nulls_last_desc(table.c.answers_accuracy),
                    *_nulls_last_desc(table.c.task_completion_rate),
                    *_nulls_last_asc(table.c.e2e_latency),
                    table.c.id,
                )
            ).all()
            result.append(
                {
                    "scenarioCode": item["scenario_code"],
                    "scenarioName": item["scenario_name"],
                    "sort": {"field": "answersAccuracy", "order": "desc"},
                    "rankings": [row_to_api(row, fields) for row in rows],
                }
            )
        return {"scenarios": result}

    def capabilities(self) -> dict[str, Any]:
        definitions = self.session.execute(
            select(tables.capability_definitions)
            .where(tables.capability_definitions.c.status == "ACTIVE")
            .order_by(
                tables.capability_definitions.c.display_order,
                tables.capability_definitions.c.id,
            )
        ).all()
        result = []
        for definition in definitions:
            item = definition._mapping
            code = item["capability_code"]
            allowed_fields = tables.CAPABILITY_FIELDS.get(code)
            if not allowed_fields or item["sort_field"] not in allowed_fields:
                raise AppError(500, 50000, f"能力 {code} 的字段配置无效")
            table = Table(item["table_name"], MetaData(), autoload_with=self.engine)
            fields = ("id", "task_name", "version", *allowed_fields, "add_time")
            sort_column = table.c[item["sort_field"]]
            order = (
                _nulls_last_desc(sort_column)
                if item["sort_order"] == "DESC"
                else _nulls_last_asc(sort_column)
            )
            rows = self.session.execute(
                select(*(table.c[field] for field in fields))
                .where(table.c.deleted_at.is_(None))
                .order_by(*order, table.c.id)
            ).all()
            result.append(
                {
                    "capabilityCode": code,
                    "capabilityName": item["capability_name"],
                    "sort": {
                        "field": snake_to_camel(item["sort_field"]),
                        "order": item["sort_order"].lower(),
                    },
                    "rankings": [row_to_api(row, fields) for row in rows],
                }
            )
        return {"capabilities": result}

    def task_list(self) -> dict[str, Any]:
        rows = self.session.execute(
            select(
                tables.model_task_definitions.c.task_code,
                tables.model_task_definitions.c.task_name,
            )
            .where(tables.model_task_definitions.c.status == "ACTIVE")
            .order_by(
                tables.model_task_definitions.c.display_order,
                tables.model_task_definitions.c.id,
            )
        ).all()
        return {
            "tasks": [
                {"taskCode": row.task_code, "taskName": row.task_name} for row in rows
            ]
        }

    def model_rankings(self, task_code: str) -> dict[str, Any]:
        definition = self.session.execute(
            select(tables.model_task_definitions).where(
                and_(
                    tables.model_task_definitions.c.task_code == task_code,
                    tables.model_task_definitions.c.status == "ACTIVE",
                )
            )
        ).one_or_none()
        if definition is None:
            raise AppError(404, 40401, "指定任务不存在")
        item = definition._mapping
        table = reflect_table(self.engine, item["table_name"])
        fields = ("id", "model_name", "score", "latency", "add_time")
        rows = self.session.execute(
            select(*(table.c[field] for field in fields))
            .where(table.c.deleted_at.is_(None))
            .order_by(
                *_nulls_last_desc(table.c.score),
                *_nulls_last_asc(table.c.latency),
                table.c.id,
            )
        ).all()
        return {
            "taskCode": item["task_code"],
            "taskName": item["task_name"],
            "sort": {"field": "score", "order": "desc"},
            "rankings": [row_to_api(row, fields) for row in rows],
        }


class AdminService:
    def __init__(
        self,
        session: Session,
        engine: Engine,
        request_id: str,
        operator_id: str,
        idempotency_key: str | None,
    ) -> None:
        self.session = session
        self.engine = engine
        self.request_id = request_id
        self.operator_id = operator_id
        self.idempotency_key = idempotency_key

    def _check_idempotency(self) -> None:
        if not self.idempotency_key:
            return
        exists = self.session.execute(
            select(tables.admin_operation_audit.c.id).where(
                and_(
                    tables.admin_operation_audit.c.idempotency_key
                    == self.idempotency_key,
                    tables.admin_operation_audit.c.status == "SUCCESS",
                )
            )
        ).first()
        if exists:
            raise AppError(409, 40901, "Idempotency-Key 已成功使用")

    def _audit(
        self,
        operation: str,
        resource_type: str,
        resource_key: str | None,
        count: int,
        snapshot: Any = None,
    ) -> None:
        self.session.execute(
            insert(tables.admin_operation_audit).values(
                request_id=self.request_id,
                idempotency_key=self.idempotency_key,
                operator_id=self.operator_id,
                operation_type=operation,
                resource_type=resource_type,
                resource_key=resource_key,
                affected_count=count,
                before_snapshot=snapshot,
                status="SUCCESS",
            )
        )

    def insert_batch(self, table: Table, models: list[Any], resource_type: str) -> dict[str, Any]:
        self._check_idempotency()
        records = [model_to_record(model) for model in models]
        try:
            flat_ids: list[Any] = []
            for record in records:
                result = cast(
                    CursorResult[Any],
                    self.session.execute(insert(table).values(**record)),
                )
                if result.inserted_primary_key and result.inserted_primary_key[0] is not None:
                    flat_ids.append(result.inserted_primary_key[0])
            self._audit("IMPORT", resource_type, None, len(records))
            self.session.commit()
        except IntegrityError as exc:
            self.session.rollback()
            raise AppError(409, 40901, "数据重复或唯一键冲突") from exc
        return {"createdCount": len(records), "ids": flat_ids}

    def _definition(self, definition_table: Table, code_column: Any, code: str) -> Any:
        row = self.session.execute(
            select(definition_table).where(
                and_(code_column == code, definition_table.c.status == "ACTIVE")
            )
        ).one_or_none()
        if row is None:
            raise AppError(404, 40401, "指定资源不存在")
        return row._mapping

    def scenario_batch(self, scenario_code: str, models: list[Any]) -> dict[str, Any]:
        definition = self._definition(
            tables.scenario_definitions,
            tables.scenario_definitions.c.scenario_code,
            scenario_code,
        )
        return self.insert_batch(
            reflect_table(self.engine, definition["table_name"]),
            models,
            "scenario_ranking",
        )

    def capability_batch(
        self, capability_code: str, raw_items: list[dict[str, Any]]
    ) -> dict[str, Any]:
        model_class = CAPABILITY_INPUT_MODELS.get(capability_code)
        if model_class is None:
            raise AppError(404, 40401, "指定能力不存在")
        try:
            models = [model_class.model_validate(item) for item in raw_items]
        except ValidationError as exc:
            raise AppError(400, 40001, str(exc)) from exc
        definition = self._definition(
            tables.capability_definitions,
            tables.capability_definitions.c.capability_code,
            capability_code,
        )
        table = Table(definition["table_name"], MetaData(), autoload_with=self.engine)
        return self.insert_batch(table, models, "capability_ranking")

    def model_task_batch(self, task_code: str, models: list[Any]) -> dict[str, Any]:
        definition = self._definition(
            tables.model_task_definitions,
            tables.model_task_definitions.c.task_code,
            task_code,
        )
        return self.insert_batch(
            reflect_table(self.engine, definition["table_name"]),
            models,
            "model_task_ranking",
        )

    def soft_delete(
        self,
        table: Table,
        record_id: int,
        resource_type: str,
        resource_key: str | None = None,
    ) -> dict[str, Any]:
        row = self.session.execute(
            select(table).where(and_(table.c.id == record_id, table.c.deleted_at.is_(None)))
        ).one_or_none()
        if row is None:
            raise AppError(404, 40401, "记录不存在或已删除")
        snapshot = {
            key: normalize_value(value)
            for key, value in row._mapping.items()
            if key != "active_model_name"
        }
        self.session.execute(
            update(table)
            .where(table.c.id == record_id)
            .values(deleted_at=datetime.now(timezone.utc))
        )
        self._audit("DELETE", resource_type, resource_key or str(record_id), 1, snapshot)
        self.session.commit()
        return {"deletedId": record_id}

    def create_scenario(self, scenario_code: str, scenario_name: str) -> dict[str, Any]:
        self._check_idempotency()
        next_order = self.session.execute(
            select(func.coalesce(func.max(tables.scenario_definitions.c.display_order), 0) + 1)
        ).scalar_one()
        try:
            result = cast(
                CursorResult[Any],
                self.session.execute(
                    insert(tables.scenario_definitions).values(
                        scenario_code=scenario_code,
                        scenario_name=scenario_name,
                        table_name=f"pending_{uuid4().hex}",
                        status="CREATING",
                        display_order=next_order,
                    )
                ),
            )
            primary_key = result.inserted_primary_key
            if not primary_key or primary_key[0] is None:
                raise RuntimeError("创建场景后未获得数据库 ID")
            scenario_id = primary_key[0]
            table_name = f"scenario_ranking_{scenario_id}"
            self.session.execute(
                update(tables.scenario_definitions)
                .where(tables.scenario_definitions.c.id == scenario_id)
                .values(table_name=table_name)
            )
            self.session.commit()
        except IntegrityError as exc:
            self.session.rollback()
            raise AppError(409, 40901, "场景编码或名称已存在") from exc

        physical_table = tables.build_scenario_table(table_name)
        try:
            physical_table.create(self.engine)
            self.session.execute(
                update(tables.scenario_definitions)
                .where(tables.scenario_definitions.c.id == scenario_id)
                .values(status="ACTIVE")
            )
            self._audit("CREATE", "scenario", scenario_code, 1)
            self.session.commit()
        except Exception:
            physical_table.drop(self.engine, checkfirst=True)
            self.session.execute(
                delete(tables.scenario_definitions).where(
                    tables.scenario_definitions.c.id == scenario_id
                )
            )
            self.session.commit()
            raise
        return {
            "id": scenario_id,
            "scenarioCode": scenario_code,
            "scenarioName": scenario_name,
            "tableCreated": True,
        }

    def create_model_task(self, task_code: str, task_name: str) -> dict[str, Any]:
        self._check_idempotency()
        next_order = self.session.execute(
            select(func.coalesce(func.max(tables.model_task_definitions.c.display_order), 0) + 1)
        ).scalar_one()
        try:
            result = cast(
                CursorResult[Any],
                self.session.execute(
                    insert(tables.model_task_definitions).values(
                        task_code=task_code,
                        task_name=task_name,
                        table_name=f"pending_{uuid4().hex}",
                        status="CREATING",
                        display_order=next_order,
                    )
                ),
            )
            primary_key = result.inserted_primary_key
            if not primary_key or primary_key[0] is None:
                raise RuntimeError("创建任务后未获得数据库 ID")
            task_id = primary_key[0]
            table_name = f"model_task_ranking_{task_id}"
            self.session.execute(
                update(tables.model_task_definitions)
                .where(tables.model_task_definitions.c.id == task_id)
                .values(table_name=table_name)
            )
            self.session.commit()
        except IntegrityError as exc:
            self.session.rollback()
            raise AppError(409, 40901, "任务编码或名称已存在") from exc

        physical_table = tables.build_model_task_table(table_name)
        try:
            physical_table.create(self.engine)
            self.session.execute(
                update(tables.model_task_definitions)
                .where(tables.model_task_definitions.c.id == task_id)
                .values(status="ACTIVE")
            )
            self._audit("CREATE", "model_task", task_code, 1)
            self.session.commit()
        except Exception:
            physical_table.drop(self.engine, checkfirst=True)
            self.session.execute(
                delete(tables.model_task_definitions).where(
                    tables.model_task_definitions.c.id == task_id
                )
            )
            self.session.commit()
            raise
        return {
            "id": task_id,
            "taskCode": task_code,
            "taskName": task_name,
            "tableCreated": True,
        }
