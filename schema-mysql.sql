-- MySQL 8.0.16+
SET NAMES utf8mb4;
SET time_zone = '+00:00';
START TRANSACTION;

CREATE TABLE platform_config (
    id TINYINT UNSIGNED PRIMARY KEY,
    platform_name VARCHAR(100) NOT NULL,
    created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    CONSTRAINT ck_platform_singleton CHECK (id = 1)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE datasets (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    description VARCHAR(2000),
    gitlab_address VARCHAR(500),
    created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    deleted_at DATETIME(3),
    active_name VARCHAR(100) GENERATED ALWAYS AS (CASE WHEN deleted_at IS NULL THEN name ELSE NULL END) STORED,
    UNIQUE KEY uk_datasets_active_name (active_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE metrics (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    description VARCHAR(2000),
    created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    deleted_at DATETIME(3),
    active_name VARCHAR(100) GENERATED ALWAYS AS (CASE WHEN deleted_at IS NULL THEN name ELSE NULL END) STORED,
    UNIQUE KEY uk_metrics_active_name (active_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE evaluation_tools (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    description VARCHAR(2000),
    gitlab_address VARCHAR(500),
    created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    deleted_at DATETIME(3),
    active_name VARCHAR(100) GENERATED ALWAYS AS (CASE WHEN deleted_at IS NULL THEN name ELSE NULL END) STORED,
    UNIQUE KEY uk_tools_active_name (active_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE scenario_definitions (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    scenario_code VARCHAR(64) NOT NULL,
    scenario_name VARCHAR(100) NOT NULL,
    table_name VARCHAR(64) NOT NULL,
    status ENUM('CREATING', 'ACTIVE', 'DISABLED') NOT NULL DEFAULT 'ACTIVE',
    display_order INT NOT NULL DEFAULT 0,
    created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    UNIQUE KEY uk_scenario_code (scenario_code),
    UNIQUE KEY uk_scenario_name (scenario_name),
    UNIQUE KEY uk_scenario_table (table_name),
    CONSTRAINT ck_scenario_code CHECK (scenario_code REGEXP '^[a-z][a-z0-9-]{1,63}$')
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE capability_definitions (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    capability_code VARCHAR(64) NOT NULL,
    capability_name VARCHAR(100) NOT NULL,
    table_name VARCHAR(64) NOT NULL,
    sort_field VARCHAR(64) NOT NULL,
    sort_order ENUM('ASC', 'DESC') NOT NULL DEFAULT 'DESC',
    display_order INT NOT NULL DEFAULT 0,
    status ENUM('ACTIVE', 'DISABLED') NOT NULL DEFAULT 'ACTIVE',
    created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    UNIQUE KEY uk_capability_code (capability_code),
    UNIQUE KEY uk_capability_name (capability_name),
    UNIQUE KEY uk_capability_table (table_name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE model_task_definitions (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    task_code VARCHAR(64) NOT NULL,
    task_name VARCHAR(100) NOT NULL,
    table_name VARCHAR(64) NOT NULL,
    status ENUM('CREATING', 'ACTIVE', 'DISABLED') NOT NULL DEFAULT 'ACTIVE',
    display_order INT NOT NULL DEFAULT 0,
    created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    UNIQUE KEY uk_task_code (task_code),
    UNIQUE KEY uk_task_name (task_name),
    UNIQUE KEY uk_task_table (table_name),
    CONSTRAINT ck_task_code CHECK (task_code REGEXP '^[a-z][a-z0-9-]{1,63}$')
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE scenario_ranking_1 (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    model_name VARCHAR(100) NOT NULL,
    answers_accuracy DECIMAL(10,6),
    skills_schedule_accuracy DECIMAL(10,6),
    task_completion_rate DECIMAL(10,6),
    first_token_latency DECIMAL(18,3),
    e2e_latency DECIMAL(18,3),
    token_consumption BIGINT UNSIGNED,
    model_stability DECIMAL(10,6),
    system_stability DECIMAL(10,6),
    add_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    deleted_at DATETIME(3),
    active_model_name VARCHAR(100) GENERATED ALWAYS AS (CASE WHEN deleted_at IS NULL THEN model_name ELSE NULL END) STORED,
    UNIQUE KEY uk_active_model (active_model_name),
    KEY idx_sort (answers_accuracy DESC, task_completion_rate DESC, e2e_latency ASC),
    CHECK (answers_accuracy BETWEEN 0 AND 1),
    CHECK (skills_schedule_accuracy BETWEEN 0 AND 1),
    CHECK (task_completion_rate BETWEEN 0 AND 1),
    CHECK (first_token_latency >= 0),
    CHECK (e2e_latency >= 0),
    CHECK (model_stability BETWEEN 0 AND 1),
    CHECK (system_stability BETWEEN 0 AND 1)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
CREATE TABLE scenario_ranking_2 LIKE scenario_ranking_1;
CREATE TABLE scenario_ranking_3 LIKE scenario_ranking_1;

CREATE TABLE capability_llm_router (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    task_name VARCHAR(100) NOT NULL,
    version VARCHAR(100) NOT NULL,
    acc DECIMAL(10,6),
    f1_score DECIMAL(10,6),
    pgr DECIMAL(10,6),
    cpt DECIMAL(18,6),
    crp DECIMAL(10,6),
    add_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    deleted_at DATETIME(3),
    active_task VARCHAR(100) GENERATED ALWAYS AS (CASE WHEN deleted_at IS NULL THEN task_name ELSE NULL END) STORED,
    active_version VARCHAR(100) GENERATED ALWAYS AS (CASE WHEN deleted_at IS NULL THEN version ELSE NULL END) STORED,
    UNIQUE KEY uk_llm_router_active (active_task, active_version),
    KEY idx_llm_router_sort (acc DESC),
    CHECK (acc BETWEEN 0 AND 1), CHECK (f1_score BETWEEN 0 AND 1),
    CHECK (pgr BETWEEN 0 AND 1), CHECK (cpt >= 0), CHECK (crp BETWEEN 0 AND 1)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE capability_memory (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    task_name VARCHAR(100) NOT NULL, version VARCHAR(100) NOT NULL,
    accuracy DECIMAL(10,6),
    model_calls_in_extraction BIGINT UNSIGNED,
    avg_latency_in_extraction DECIMAL(18,3),
    model_calls_in_retrieval BIGINT UNSIGNED,
    avg_latency_in_retrieval DECIMAL(18,3),
    add_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3), deleted_at DATETIME(3),
    active_task VARCHAR(100) GENERATED ALWAYS AS (CASE WHEN deleted_at IS NULL THEN task_name ELSE NULL END) STORED,
    active_version VARCHAR(100) GENERATED ALWAYS AS (CASE WHEN deleted_at IS NULL THEN version ELSE NULL END) STORED,
    UNIQUE KEY uk_memory_active (active_task, active_version), KEY idx_memory_sort (accuracy DESC),
    CHECK (accuracy BETWEEN 0 AND 1), CHECK (avg_latency_in_extraction >= 0), CHECK (avg_latency_in_retrieval >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE capability_context (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    task_name VARCHAR(100) NOT NULL, version VARCHAR(100) NOT NULL,
    avg_loyalty DECIMAL(10,6), avg_coverage_rate DECIMAL(10,6),
    latency DECIMAL(18,3), compression_rate DECIMAL(10,6),
    add_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3), deleted_at DATETIME(3),
    active_task VARCHAR(100) GENERATED ALWAYS AS (CASE WHEN deleted_at IS NULL THEN task_name ELSE NULL END) STORED,
    active_version VARCHAR(100) GENERATED ALWAYS AS (CASE WHEN deleted_at IS NULL THEN version ELSE NULL END) STORED,
    UNIQUE KEY uk_context_active (active_task, active_version), KEY idx_context_sort (avg_loyalty DESC),
    CHECK (avg_loyalty BETWEEN 0 AND 1), CHECK (avg_coverage_rate BETWEEN 0 AND 1),
    CHECK (latency >= 0), CHECK (compression_rate BETWEEN 0 AND 1)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE capability_agentic_rl (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    task_name VARCHAR(100) NOT NULL, version VARCHAR(100) NOT NULL,
    json_accuracy DECIMAL(10,6), f1_score DECIMAL(10,6), subagent_accuracy DECIMAL(10,6),
    subagent_recall DECIMAL(10,6), e2e_score DECIMAL(10,6),
    add_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3), deleted_at DATETIME(3),
    active_task VARCHAR(100) GENERATED ALWAYS AS (CASE WHEN deleted_at IS NULL THEN task_name ELSE NULL END) STORED,
    active_version VARCHAR(100) GENERATED ALWAYS AS (CASE WHEN deleted_at IS NULL THEN version ELSE NULL END) STORED,
    UNIQUE KEY uk_agentic_active (active_task, active_version), KEY idx_agentic_sort (e2e_score DESC),
    CHECK (json_accuracy BETWEEN 0 AND 1), CHECK (f1_score BETWEEN 0 AND 1),
    CHECK (subagent_accuracy BETWEEN 0 AND 1), CHECK (subagent_recall BETWEEN 0 AND 1),
    CHECK (e2e_score BETWEEN 0 AND 1)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE capability_experience_evolution (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    task_name VARCHAR(100) NOT NULL, version VARCHAR(100) NOT NULL,
    train_range VARCHAR(500), train_score DECIMAL(18,6), test_score DECIMAL(18,6),
    experiences BIGINT UNSIGNED, experience_token_number BIGINT UNSIGNED,
    avg_latency_in_plan DECIMAL(18,3),
    add_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3), deleted_at DATETIME(3),
    active_task VARCHAR(100) GENERATED ALWAYS AS (CASE WHEN deleted_at IS NULL THEN task_name ELSE NULL END) STORED,
    active_version VARCHAR(100) GENERATED ALWAYS AS (CASE WHEN deleted_at IS NULL THEN version ELSE NULL END) STORED,
    UNIQUE KEY uk_experience_active (active_task, active_version), KEY idx_experience_sort (test_score DESC),
    CHECK (train_score >= 0), CHECK (test_score >= 0), CHECK (avg_latency_in_plan >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE capability_skills_evolution (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    task_name VARCHAR(100) NOT NULL, version VARCHAR(100) NOT NULL,
    avg_answer_score DECIMAL(18,6), avg_interaction_number DECIMAL(18,6),
    avg_token_consumption BIGINT UNSIGNED, avg_e2e_latency DECIMAL(18,3),
    add_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3), deleted_at DATETIME(3),
    active_task VARCHAR(100) GENERATED ALWAYS AS (CASE WHEN deleted_at IS NULL THEN task_name ELSE NULL END) STORED,
    active_version VARCHAR(100) GENERATED ALWAYS AS (CASE WHEN deleted_at IS NULL THEN version ELSE NULL END) STORED,
    UNIQUE KEY uk_skills_active (active_task, active_version), KEY idx_skills_sort (avg_answer_score DESC),
    CHECK (avg_answer_score >= 0), CHECK (avg_interaction_number >= 0), CHECK (avg_e2e_latency >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE capability_cache (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    task_name VARCHAR(100) NOT NULL, version VARCHAR(100) NOT NULL,
    hit_rate DECIMAL(10,6),
    add_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3), deleted_at DATETIME(3),
    active_task VARCHAR(100) GENERATED ALWAYS AS (CASE WHEN deleted_at IS NULL THEN task_name ELSE NULL END) STORED,
    active_version VARCHAR(100) GENERATED ALWAYS AS (CASE WHEN deleted_at IS NULL THEN version ELSE NULL END) STORED,
    UNIQUE KEY uk_cache_active (active_task, active_version), KEY idx_cache_sort (hit_rate DESC),
    CHECK (hit_rate BETWEEN 0 AND 1)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE capability_moa (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    task_name VARCHAR(100) NOT NULL, version VARCHAR(100) NOT NULL,
    mt_bench DECIMAL(18,6), flask DECIMAL(18,6), alpaca_eval DECIMAL(18,6), latency DECIMAL(18,3),
    add_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3), deleted_at DATETIME(3),
    active_task VARCHAR(100) GENERATED ALWAYS AS (CASE WHEN deleted_at IS NULL THEN task_name ELSE NULL END) STORED,
    active_version VARCHAR(100) GENERATED ALWAYS AS (CASE WHEN deleted_at IS NULL THEN version ELSE NULL END) STORED,
    UNIQUE KEY uk_moa_active (active_task, active_version), KEY idx_moa_sort (mt_bench DESC),
    CHECK (mt_bench >= 0), CHECK (flask >= 0), CHECK (alpaca_eval >= 0), CHECK (latency >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE model_task_ranking_1 (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    model_name VARCHAR(100) NOT NULL,
    score DECIMAL(18,6) NOT NULL,
    latency DECIMAL(18,3),
    add_time DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    deleted_at DATETIME(3),
    active_model_name VARCHAR(100) GENERATED ALWAYS AS (CASE WHEN deleted_at IS NULL THEN model_name ELSE NULL END) STORED,
    UNIQUE KEY uk_active_model (active_model_name),
    KEY idx_sort (score DESC, latency ASC),
    CHECK (score >= 0), CHECK (latency >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
CREATE TABLE model_task_ranking_2 LIKE model_task_ranking_1;

CREATE TABLE admin_operation_audit (
    id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    request_id VARCHAR(64) NOT NULL,
    idempotency_key VARCHAR(128),
    operator_id VARCHAR(100) NOT NULL,
    operation_type ENUM('CREATE', 'DELETE', 'IMPORT') NOT NULL,
    resource_type VARCHAR(64) NOT NULL,
    resource_key VARCHAR(200),
    affected_count INT UNSIGNED NOT NULL DEFAULT 0,
    before_snapshot JSON,
    status ENUM('SUCCESS', 'FAILED') NOT NULL,
    created_at DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
    UNIQUE KEY uk_audit_idempotency (idempotency_key),
    KEY idx_audit_operator_time (operator_id, created_at DESC)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

INSERT INTO platform_config(id, platform_name) VALUES (1, 'BankBench');
INSERT INTO scenario_definitions(id, scenario_code, scenario_name, table_name, display_order) VALUES
 (1,'private-wealth-opc','私财OPC','scenario_ranking_1',1),
 (2,'my-assistant','我的助理','scenario_ranking_2',2),
 (3,'cousins','表哥表姐','scenario_ranking_3',3);
INSERT INTO capability_definitions
 (id, capability_code, capability_name, table_name, sort_field, sort_order, display_order) VALUES
 (1,'llm-router','LLMrouter','capability_llm_router','acc','DESC',1),
 (2,'memory','记忆','capability_memory','accuracy','DESC',2),
 (3,'context','上下文','capability_context','avg_loyalty','DESC',3),
 (4,'agentic-rl','AgenticRL','capability_agentic_rl','e2e_score','DESC',4),
 (5,'experience-evolution','经验自进化','capability_experience_evolution','test_score','DESC',5),
 (6,'skills-evolution','skills自进化','capability_skills_evolution','avg_answer_score','DESC',6),
 (7,'cache','cache','capability_cache','hit_rate','DESC',7),
 (8,'moa','MOA','capability_moa','mt_bench','DESC',8);
INSERT INTO model_task_definitions(id, task_code, task_name, table_name, display_order) VALUES
 (1,'collection','催收','model_task_ranking_1',1),
 (2,'quick-service','快捷服务','model_task_ranking_2',2);

COMMIT;
