import re
from typing import Any

from sqlalchemy import (
    JSON,
    BigInteger,
    CheckConstraint,
    Column,
    Computed,
    DateTime,
    Index,
    Integer,
    MetaData,
    Numeric,
    String,
    Table,
    func,
)

metadata = MetaData()
ID_TYPE = BigInteger().with_variant(Integer(), "sqlite")

platform_config = Table(
    "platform_config",
    metadata,
    Column("id", BigInteger, primary_key=True),
    Column("platform_name", String(100), nullable=False),
    Column("created_at", DateTime(timezone=True), nullable=False, server_default=func.now()),
)


def _content_table(name: str, *, with_url: bool) -> Table:
    columns: list[Any] = [
        Column("id", BigInteger, primary_key=True),
        Column("name", String(100), nullable=False),
        Column("description", String(2000)),
    ]
    if with_url:
        columns.append(Column("gitlab_address", String(500)))
    columns.extend(
        [
            Column(
                "created_at",
                DateTime(timezone=True),
                nullable=False,
                server_default=func.now(),
            ),
            Column("deleted_at", DateTime(timezone=True)),
        ]
    )
    return Table(name, metadata, *columns)


datasets = _content_table("datasets", with_url=True)
metrics = _content_table("metrics", with_url=False)
evaluation_tools = _content_table("evaluation_tools", with_url=True)

scenario_definitions = Table(
    "scenario_definitions",
    metadata,
    Column("id", BigInteger, primary_key=True),
    Column("scenario_code", String(64), nullable=False, unique=True),
    Column("scenario_name", String(100), nullable=False, unique=True),
    Column("table_name", String(64), nullable=False, unique=True),
    Column("status", String(16), nullable=False),
    Column("display_order", BigInteger, nullable=False),
    Column("created_at", DateTime(timezone=True), nullable=False, server_default=func.now()),
)

capability_definitions = Table(
    "capability_definitions",
    metadata,
    Column("id", BigInteger, primary_key=True),
    Column("capability_code", String(64), nullable=False, unique=True),
    Column("capability_name", String(100), nullable=False, unique=True),
    Column("table_name", String(64), nullable=False, unique=True),
    Column("sort_field", String(64), nullable=False),
    Column("sort_order", String(4), nullable=False),
    Column("display_order", BigInteger, nullable=False),
    Column("status", String(16), nullable=False),
    Column("created_at", DateTime(timezone=True), nullable=False, server_default=func.now()),
)

model_task_definitions = Table(
    "model_task_definitions",
    metadata,
    Column("id", BigInteger, primary_key=True),
    Column("task_code", String(64), nullable=False, unique=True),
    Column("task_name", String(100), nullable=False, unique=True),
    Column("table_name", String(64), nullable=False, unique=True),
    Column("status", String(16), nullable=False),
    Column("display_order", BigInteger, nullable=False),
    Column("created_at", DateTime(timezone=True), nullable=False, server_default=func.now()),
)

admin_operation_audit = Table(
    "admin_operation_audit",
    metadata,
    Column("id", BigInteger, primary_key=True),
    Column("request_id", String(64), nullable=False),
    Column("idempotency_key", String(128)),
    Column("operator_id", String(100), nullable=False),
    Column("operation_type", String(16), nullable=False),
    Column("resource_type", String(64), nullable=False),
    Column("resource_key", String(200)),
    Column("affected_count", BigInteger, nullable=False),
    Column("before_snapshot", JSON),
    Column("status", String(16), nullable=False),
    Column("created_at", DateTime(timezone=True), nullable=False, server_default=func.now()),
)

CAPABILITY_FIELDS: dict[str, tuple[str, ...]] = {
    "llm-router": ("acc", "f1_score", "pgr", "cpt", "crp"),
    "memory": (
        "accuracy",
        "model_calls_in_extraction",
        "avg_latency_in_extraction",
        "model_calls_in_retrieval",
        "avg_latency_in_retrieval",
    ),
    "context": ("avg_loyalty", "avg_coverage_rate", "latency", "compression_rate"),
    "agentic-rl": (
        "json_accuracy",
        "f1_score",
        "subagent_accuracy",
        "subagent_recall",
        "e2e_score",
    ),
    "experience-evolution": (
        "train_range",
        "train_score",
        "test_score",
        "experiences",
        "experience_token_number",
        "avg_latency_in_plan",
    ),
    "skills-evolution": (
        "avg_answer_score",
        "avg_interaction_number",
        "avg_token_consumption",
        "avg_e2e_latency",
    ),
    "cache": ("hit_rate",),
    "moa": ("mt_bench", "flask", "alpaca_eval", "latency"),
}

TABLE_NAME_PATTERN = re.compile(r"^(scenario_ranking|model_task_ranking)_[1-9]\d*$")


def validate_dynamic_table_name(table_name: str) -> str:
    if not TABLE_NAME_PATTERN.fullmatch(table_name):
        raise ValueError("非法动态榜单表名")
    return table_name


def build_scenario_table(table_name: str, target_metadata: MetaData | None = None) -> Table:
    validate_dynamic_table_name(table_name)
    md = target_metadata or MetaData()
    table = Table(
        table_name,
        md,
        Column("id", ID_TYPE, primary_key=True, autoincrement=True),
        Column("model_name", String(100), nullable=False),
        Column("answers_accuracy", Numeric(10, 6)),
        Column("skills_schedule_accuracy", Numeric(10, 6)),
        Column("task_completion_rate", Numeric(10, 6)),
        Column("first_token_latency", Numeric(18, 3)),
        Column("e2e_latency", Numeric(18, 3)),
        Column("token_consumption", BigInteger),
        Column("model_stability", Numeric(10, 6)),
        Column("system_stability", Numeric(10, 6)),
        Column("add_time", DateTime(timezone=True), nullable=False, server_default=func.now()),
        Column("created_at", DateTime(timezone=True), nullable=False, server_default=func.now()),
        Column("deleted_at", DateTime(timezone=True)),
        Column(
            "active_model_name",
            String(100),
            Computed("CASE WHEN deleted_at IS NULL THEN model_name ELSE NULL END", persisted=True),
        ),
        CheckConstraint("answers_accuracy BETWEEN 0 AND 1"),
        CheckConstraint("skills_schedule_accuracy BETWEEN 0 AND 1"),
        CheckConstraint("task_completion_rate BETWEEN 0 AND 1"),
        CheckConstraint("first_token_latency >= 0"),
        CheckConstraint("e2e_latency >= 0"),
        CheckConstraint("model_stability BETWEEN 0 AND 1"),
        CheckConstraint("system_stability BETWEEN 0 AND 1"),
    )
    Index(None, table.c.active_model_name, unique=True)
    Index(
        None,
        table.c.answers_accuracy.desc(),
        table.c.task_completion_rate.desc(),
        table.c.e2e_latency.asc(),
    )
    return table


def build_model_task_table(table_name: str, target_metadata: MetaData | None = None) -> Table:
    validate_dynamic_table_name(table_name)
    md = target_metadata or MetaData()
    table = Table(
        table_name,
        md,
        Column("id", ID_TYPE, primary_key=True, autoincrement=True),
        Column("model_name", String(100), nullable=False),
        Column("score", Numeric(18, 6), nullable=False),
        Column("latency", Numeric(18, 3)),
        Column("add_time", DateTime(timezone=True), nullable=False, server_default=func.now()),
        Column("created_at", DateTime(timezone=True), nullable=False, server_default=func.now()),
        Column("deleted_at", DateTime(timezone=True)),
        Column(
            "active_model_name",
            String(100),
            Computed("CASE WHEN deleted_at IS NULL THEN model_name ELSE NULL END", persisted=True),
        ),
        CheckConstraint("score >= 0"),
        CheckConstraint("latency >= 0"),
    )
    Index(None, table.c.active_model_name, unique=True)
    Index(None, table.c.score.desc(), table.c.latency.asc())
    return table
