PRAGMA foreign_keys = ON;
BEGIN;

CREATE TABLE platform_config (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    platform_name TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE datasets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    description TEXT,
    gitlab_address TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    deleted_at TEXT
);
CREATE UNIQUE INDEX uk_datasets_active_name ON datasets(name) WHERE deleted_at IS NULL;

CREATE TABLE metrics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    description TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    deleted_at TEXT
);
CREATE UNIQUE INDEX uk_metrics_active_name ON metrics(name) WHERE deleted_at IS NULL;

CREATE TABLE evaluation_tools (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    description TEXT,
    gitlab_address TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    deleted_at TEXT
);
CREATE UNIQUE INDEX uk_tools_active_name ON evaluation_tools(name) WHERE deleted_at IS NULL;

CREATE TABLE scenario_definitions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    scenario_code TEXT NOT NULL UNIQUE CHECK (
        length(scenario_code) BETWEEN 2 AND 64
        AND substr(scenario_code, 1, 1) GLOB '[a-z]'
        AND scenario_code NOT GLOB '*[^a-z0-9-]*'
    ),
    scenario_name TEXT NOT NULL UNIQUE,
    table_name TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL DEFAULT 'ACTIVE' CHECK (status IN ('CREATING', 'ACTIVE', 'DISABLED')),
    display_order INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE capability_definitions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    capability_code TEXT NOT NULL UNIQUE,
    capability_name TEXT NOT NULL UNIQUE,
    table_name TEXT NOT NULL UNIQUE,
    sort_field TEXT NOT NULL,
    sort_order TEXT NOT NULL DEFAULT 'DESC' CHECK (sort_order IN ('ASC', 'DESC')),
    display_order INTEGER NOT NULL DEFAULT 0,
    status TEXT NOT NULL DEFAULT 'ACTIVE' CHECK (status IN ('ACTIVE', 'DISABLED')),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE model_task_definitions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_code TEXT NOT NULL UNIQUE CHECK (
        length(task_code) BETWEEN 2 AND 64
        AND substr(task_code, 1, 1) GLOB '[a-z]'
        AND task_code NOT GLOB '*[^a-z0-9-]*'
    ),
    task_name TEXT NOT NULL UNIQUE,
    table_name TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL DEFAULT 'ACTIVE' CHECK (status IN ('CREATING', 'ACTIVE', 'DISABLED')),
    display_order INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE scenario_ranking_1 (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    model_name TEXT NOT NULL,
    answers_accuracy NUMERIC CHECK (answers_accuracy BETWEEN 0 AND 1),
    skills_schedule_accuracy NUMERIC CHECK (skills_schedule_accuracy BETWEEN 0 AND 1),
    task_completion_rate NUMERIC CHECK (task_completion_rate BETWEEN 0 AND 1),
    first_token_latency NUMERIC CHECK (first_token_latency >= 0),
    e2e_latency NUMERIC CHECK (e2e_latency >= 0),
    token_consumption INTEGER CHECK (token_consumption >= 0),
    model_stability NUMERIC CHECK (model_stability BETWEEN 0 AND 1),
    system_stability NUMERIC CHECK (system_stability BETWEEN 0 AND 1),
    add_time TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    deleted_at TEXT
);
CREATE UNIQUE INDEX uk_scenario_1_active_model ON scenario_ranking_1(model_name) WHERE deleted_at IS NULL;
CREATE INDEX idx_scenario_1_sort ON scenario_ranking_1(answers_accuracy DESC, task_completion_rate DESC, e2e_latency ASC);

CREATE TABLE scenario_ranking_2 (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    model_name TEXT NOT NULL,
    answers_accuracy NUMERIC CHECK (answers_accuracy BETWEEN 0 AND 1),
    skills_schedule_accuracy NUMERIC CHECK (skills_schedule_accuracy BETWEEN 0 AND 1),
    task_completion_rate NUMERIC CHECK (task_completion_rate BETWEEN 0 AND 1),
    first_token_latency NUMERIC CHECK (first_token_latency >= 0),
    e2e_latency NUMERIC CHECK (e2e_latency >= 0),
    token_consumption INTEGER CHECK (token_consumption >= 0),
    model_stability NUMERIC CHECK (model_stability BETWEEN 0 AND 1),
    system_stability NUMERIC CHECK (system_stability BETWEEN 0 AND 1),
    add_time TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    deleted_at TEXT
);
CREATE UNIQUE INDEX uk_scenario_2_active_model ON scenario_ranking_2(model_name) WHERE deleted_at IS NULL;
CREATE INDEX idx_scenario_2_sort ON scenario_ranking_2(answers_accuracy DESC, task_completion_rate DESC, e2e_latency ASC);

CREATE TABLE scenario_ranking_3 (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    model_name TEXT NOT NULL,
    answers_accuracy NUMERIC CHECK (answers_accuracy BETWEEN 0 AND 1),
    skills_schedule_accuracy NUMERIC CHECK (skills_schedule_accuracy BETWEEN 0 AND 1),
    task_completion_rate NUMERIC CHECK (task_completion_rate BETWEEN 0 AND 1),
    first_token_latency NUMERIC CHECK (first_token_latency >= 0),
    e2e_latency NUMERIC CHECK (e2e_latency >= 0),
    token_consumption INTEGER CHECK (token_consumption >= 0),
    model_stability NUMERIC CHECK (model_stability BETWEEN 0 AND 1),
    system_stability NUMERIC CHECK (system_stability BETWEEN 0 AND 1),
    add_time TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    deleted_at TEXT
);
CREATE UNIQUE INDEX uk_scenario_3_active_model ON scenario_ranking_3(model_name) WHERE deleted_at IS NULL;
CREATE INDEX idx_scenario_3_sort ON scenario_ranking_3(answers_accuracy DESC, task_completion_rate DESC, e2e_latency ASC);

CREATE TABLE capability_llm_router (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_name TEXT NOT NULL,
    version TEXT NOT NULL,
    acc NUMERIC CHECK (acc BETWEEN 0 AND 1),
    f1_score NUMERIC CHECK (f1_score BETWEEN 0 AND 1),
    pgr NUMERIC CHECK (pgr BETWEEN 0 AND 1),
    cpt NUMERIC CHECK (cpt >= 0),
    crp NUMERIC CHECK (crp BETWEEN 0 AND 1),
    add_time TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    deleted_at TEXT
);
CREATE UNIQUE INDEX uk_llm_router_active ON capability_llm_router(task_name, version) WHERE deleted_at IS NULL;
CREATE INDEX idx_llm_router_sort ON capability_llm_router(acc DESC);

CREATE TABLE capability_memory (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_name TEXT NOT NULL,
    version TEXT NOT NULL,
    accuracy NUMERIC CHECK (accuracy BETWEEN 0 AND 1),
    model_calls_in_extraction INTEGER CHECK (model_calls_in_extraction >= 0),
    avg_latency_in_extraction NUMERIC CHECK (avg_latency_in_extraction >= 0),
    model_calls_in_retrieval INTEGER CHECK (model_calls_in_retrieval >= 0),
    avg_latency_in_retrieval NUMERIC CHECK (avg_latency_in_retrieval >= 0),
    add_time TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    deleted_at TEXT
);
CREATE UNIQUE INDEX uk_memory_active ON capability_memory(task_name, version) WHERE deleted_at IS NULL;
CREATE INDEX idx_memory_sort ON capability_memory(accuracy DESC);

CREATE TABLE capability_context (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_name TEXT NOT NULL,
    version TEXT NOT NULL,
    avg_loyalty NUMERIC CHECK (avg_loyalty BETWEEN 0 AND 1),
    avg_coverage_rate NUMERIC CHECK (avg_coverage_rate BETWEEN 0 AND 1),
    latency NUMERIC CHECK (latency >= 0),
    compression_rate NUMERIC CHECK (compression_rate BETWEEN 0 AND 1),
    add_time TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    deleted_at TEXT
);
CREATE UNIQUE INDEX uk_context_active ON capability_context(task_name, version) WHERE deleted_at IS NULL;
CREATE INDEX idx_context_sort ON capability_context(avg_loyalty DESC);

CREATE TABLE capability_agentic_rl (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_name TEXT NOT NULL,
    version TEXT NOT NULL,
    json_accuracy NUMERIC CHECK (json_accuracy BETWEEN 0 AND 1),
    f1_score NUMERIC CHECK (f1_score BETWEEN 0 AND 1),
    subagent_accuracy NUMERIC CHECK (subagent_accuracy BETWEEN 0 AND 1),
    subagent_recall NUMERIC CHECK (subagent_recall BETWEEN 0 AND 1),
    e2e_score NUMERIC CHECK (e2e_score BETWEEN 0 AND 1),
    add_time TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    deleted_at TEXT
);
CREATE UNIQUE INDEX uk_agentic_rl_active ON capability_agentic_rl(task_name, version) WHERE deleted_at IS NULL;
CREATE INDEX idx_agentic_rl_sort ON capability_agentic_rl(e2e_score DESC);

CREATE TABLE capability_experience_evolution (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_name TEXT NOT NULL,
    version TEXT NOT NULL,
    train_range TEXT,
    train_score NUMERIC CHECK (train_score >= 0),
    test_score NUMERIC CHECK (test_score >= 0),
    experiences INTEGER CHECK (experiences >= 0),
    experience_token_number INTEGER CHECK (experience_token_number >= 0),
    avg_latency_in_plan NUMERIC CHECK (avg_latency_in_plan >= 0),
    add_time TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    deleted_at TEXT
);
CREATE UNIQUE INDEX uk_experience_active ON capability_experience_evolution(task_name, version) WHERE deleted_at IS NULL;
CREATE INDEX idx_experience_sort ON capability_experience_evolution(test_score DESC);

CREATE TABLE capability_skills_evolution (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_name TEXT NOT NULL,
    version TEXT NOT NULL,
    avg_answer_score NUMERIC CHECK (avg_answer_score >= 0),
    avg_interaction_number NUMERIC CHECK (avg_interaction_number >= 0),
    avg_token_consumption INTEGER CHECK (avg_token_consumption >= 0),
    avg_e2e_latency NUMERIC CHECK (avg_e2e_latency >= 0),
    add_time TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    deleted_at TEXT
);
CREATE UNIQUE INDEX uk_skills_active ON capability_skills_evolution(task_name, version) WHERE deleted_at IS NULL;
CREATE INDEX idx_skills_sort ON capability_skills_evolution(avg_answer_score DESC);

CREATE TABLE capability_cache (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_name TEXT NOT NULL,
    version TEXT NOT NULL,
    hit_rate NUMERIC CHECK (hit_rate BETWEEN 0 AND 1),
    add_time TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    deleted_at TEXT
);
CREATE UNIQUE INDEX uk_cache_active ON capability_cache(task_name, version) WHERE deleted_at IS NULL;
CREATE INDEX idx_cache_sort ON capability_cache(hit_rate DESC);

CREATE TABLE capability_moa (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task_name TEXT NOT NULL,
    version TEXT NOT NULL,
    mt_bench NUMERIC CHECK (mt_bench >= 0),
    flask NUMERIC CHECK (flask >= 0),
    alpaca_eval NUMERIC CHECK (alpaca_eval >= 0),
    latency NUMERIC CHECK (latency >= 0),
    add_time TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    deleted_at TEXT
);
CREATE UNIQUE INDEX uk_moa_active ON capability_moa(task_name, version) WHERE deleted_at IS NULL;
CREATE INDEX idx_moa_sort ON capability_moa(mt_bench DESC);

CREATE TABLE model_task_ranking_1 (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    model_name TEXT NOT NULL,
    score NUMERIC NOT NULL CHECK (score >= 0),
    latency NUMERIC CHECK (latency >= 0),
    add_time TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    deleted_at TEXT
);
CREATE UNIQUE INDEX uk_model_task_1_active ON model_task_ranking_1(model_name) WHERE deleted_at IS NULL;
CREATE INDEX idx_model_task_1_sort ON model_task_ranking_1(score DESC, latency ASC);

CREATE TABLE model_task_ranking_2 (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    model_name TEXT NOT NULL,
    score NUMERIC NOT NULL CHECK (score >= 0),
    latency NUMERIC CHECK (latency >= 0),
    add_time TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    deleted_at TEXT
);
CREATE UNIQUE INDEX uk_model_task_2_active ON model_task_ranking_2(model_name) WHERE deleted_at IS NULL;
CREATE INDEX idx_model_task_2_sort ON model_task_ranking_2(score DESC, latency ASC);

CREATE TABLE admin_operation_audit (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    request_id TEXT NOT NULL,
    idempotency_key TEXT,
    operator_id TEXT NOT NULL,
    operation_type TEXT NOT NULL CHECK (operation_type IN ('CREATE', 'DELETE', 'IMPORT')),
    resource_type TEXT NOT NULL,
    resource_key TEXT,
    affected_count INTEGER NOT NULL DEFAULT 0 CHECK (affected_count >= 0),
    before_snapshot TEXT,
    status TEXT NOT NULL CHECK (status IN ('SUCCESS', 'FAILED')),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE UNIQUE INDEX uk_audit_idempotency ON admin_operation_audit(idempotency_key) WHERE idempotency_key IS NOT NULL;
CREATE INDEX idx_audit_operator_time ON admin_operation_audit(operator_id, created_at DESC);

INSERT INTO platform_config(id, platform_name) VALUES (1, 'BankBench');
INSERT INTO scenario_definitions(id, scenario_code, scenario_name, table_name, display_order) VALUES
    (1, 'private-wealth-opc', '私财OPC', 'scenario_ranking_1', 1),
    (2, 'my-assistant', '我的助理', 'scenario_ranking_2', 2),
    (3, 'cousins', '表哥表姐', 'scenario_ranking_3', 3);
INSERT INTO capability_definitions
    (id, capability_code, capability_name, table_name, sort_field, sort_order, display_order) VALUES
    (1, 'llm-router', 'LLMrouter', 'capability_llm_router', 'acc', 'DESC', 1),
    (2, 'memory', '记忆', 'capability_memory', 'accuracy', 'DESC', 2),
    (3, 'context', '上下文', 'capability_context', 'avg_loyalty', 'DESC', 3),
    (4, 'agentic-rl', 'AgenticRL', 'capability_agentic_rl', 'e2e_score', 'DESC', 4),
    (5, 'experience-evolution', '经验自进化', 'capability_experience_evolution', 'test_score', 'DESC', 5),
    (6, 'skills-evolution', 'skills自进化', 'capability_skills_evolution', 'avg_answer_score', 'DESC', 6),
    (7, 'cache', 'cache', 'capability_cache', 'hit_rate', 'DESC', 7),
    (8, 'moa', 'MOA', 'capability_moa', 'mt_bench', 'DESC', 8);
INSERT INTO model_task_definitions(id, task_code, task_name, table_name, display_order) VALUES
    (1, 'collection', '催收', 'model_task_ranking_1', 1),
    (2, 'quick-service', '快捷服务', 'model_task_ranking_2', 2);

COMMIT;
