# BankBench PostgreSQL 数据库初始化指南

## 1. 环境要求

- PostgreSQL 14 或更高版本，已验证 PostgreSQL 17.11。
- Python 3.10。
- 数据库编码使用 UTF-8。
- 数据库、连接会话和应用服务器统一使用 UTC。
- 默认使用 `public` Schema。

初始化脚本为 `schema-postgresql.sql`，仅适用于全新的空数据库，不是可重复执行的迁移脚本。

## 2. 安装项目及 PostgreSQL 驱动

```powershell
python -m uv venv --python 3.10 .venv
python -m uv pip install --python .venv\Scripts\python.exe -e ".[postgresql]"
```

项目使用 psycopg 3。确认驱动安装成功：

```powershell
.\.venv\Scripts\python.exe -c "import psycopg; print(psycopg.__version__)"
```

## 3. 创建数据库和账号

先使用 PostgreSQL 管理员账号连接：

```powershell
psql -h 127.0.0.1 -p 5432 -U postgres -d postgres
```

创建应用账号：

```sql
CREATE ROLE bankbench_user
    LOGIN
    PASSWORD '请替换为高强度密码'
    NOSUPERUSER
    NOCREATEDB
    NOCREATEROLE
    NOREPLICATION;
```

创建数据库并指定所有者：

```sql
CREATE DATABASE bankbench
    OWNER bankbench_user
    ENCODING 'UTF8'
    TEMPLATE template0;
```

切换到新数据库：

```sql
\connect bankbench
```

配置 Schema 权限：

```sql
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
GRANT USAGE, CREATE ON SCHEMA public TO bankbench_user;
ALTER ROLE bankbench_user IN DATABASE bankbench
    SET search_path TO public;
ALTER ROLE bankbench_user IN DATABASE bankbench
    SET timezone TO 'UTC';
```

不要在生产环境使用 `postgres` 超级用户连接应用。当前服务支持扩展场景和模型任务时动态创建榜单表，因此应用账号需要在 `public` Schema 中创建表和索引的权限。

## 4. 配置客户端访问

PostgreSQL 必须允许应用服务器连接。检查 `postgresql.conf`：

```conf
listen_addresses = 'localhost'
port = 5432
```

应用与数据库不在同一台服务器时，将 `listen_addresses` 配置为明确的内网地址，不建议直接使用 `*`。

检查 `pg_hba.conf`，本机示例：

```conf
host    bankbench    bankbench_user    127.0.0.1/32    scram-sha-256
host    bankbench    bankbench_user    ::1/128         scram-sha-256
```

修改配置后重载：

```sql
SELECT pg_reload_conf();
```

或重启 PostgreSQL 服务。

## 5. 配置 `.env`

复制示例文件：

```powershell
Copy-Item .env.example .env
```

使用 PostgreSQL 配置：

```env
APP_ENV=development
APP_NAME=BankBench

DATABASE_URL=postgresql+psycopg://bankbench_user:请替换密码@127.0.0.1:5432/bankbench

AUTH_PROVIDER=static_token
ADMIN_STATIC_TOKEN=请替换为本地管理员Token

CACHE_TTL_SECONDS=60
DB_POOL_SIZE=10
DB_MAX_OVERFLOW=20
```

生产环境使用 TLS 时可增加：

```env
DATABASE_URL=postgresql+psycopg://bankbench_user:请替换密码@db.example.com:5432/bankbench?sslmode=require
```

如果密码包含 `@`、`:`、`/`、`#`、`?`、`%` 等字符，必须先进行 URL 编码：

```powershell
.\.venv\Scripts\python.exe -c "from urllib.parse import quote_plus; print(quote_plus('原始密码'))"
```

生产环境应设置 `APP_ENV=production`。当前代码尚未接入正式 JWT 插件，生产环境不能使用 `static_token`，应完成内部身份系统接入后再部署。

## 6. 初始化数据库

### 推荐方式：项目初始化命令

确认 `.env` 中的 `DATABASE_URL` 指向新建的空数据库，然后执行：

```powershell
.\.venv\Scripts\python.exe -m app.cli init-db
```

成功输出：

```text
数据库初始化完成：postgresql
```

该命令根据 `DATABASE_URL` 自动选择 `schema-postgresql.sql`。

### 备选方式：直接执行 SQL

```powershell
psql `
    -h 127.0.0.1 `
    -p 5432 `
    -U bankbench_user `
    -d bankbench `
    -v ON_ERROR_STOP=1 `
    -f .\schema-postgresql.sql
```

Linux/macOS：

```bash
psql \
  -h 127.0.0.1 \
  -p 5432 \
  -U bankbench_user \
  -d bankbench \
  -v ON_ERROR_STOP=1 \
  -f schema-postgresql.sql
```

`ON_ERROR_STOP=1` 可确保任意 SQL 失败时立即停止，避免忽略初始化错误。

## 7. 初始化内容

空库初始化后包含 21 张业务表：

- 1 张平台配置表。
- 3 张首页内容表。
- 3 张场景、能力、模型任务元数据表。
- 3 张初始场景榜单表。
- 8 张独立能力榜单表。
- 2 张初始模型任务榜单表。
- 1 张管理员操作审计表。

同时预置：

- 场景：私财 OPC、我的助理、表哥表姐。
- 能力：LLMrouter、记忆、上下文、AgenticRL、经验自进化、skills 自进化、cache、MOA。
- 模型任务：催收、快捷服务。

初始化脚本不会写入模拟榜单数据。

## 8. 初始化结果检查

连接数据库：

```powershell
psql -h 127.0.0.1 -p 5432 -U bankbench_user -d bankbench
```

检查表数量：

```sql
SELECT COUNT(*) AS table_count
FROM information_schema.tables
WHERE table_schema = 'public'
  AND table_type = 'BASE TABLE';
```

初始结果应为：

```text
21
```

检查元数据：

```sql
SELECT scenario_code, scenario_name, table_name, status
FROM scenario_definitions
ORDER BY display_order;

SELECT capability_code, capability_name, table_name, sort_field, sort_order
FROM capability_definitions
ORDER BY display_order;

SELECT task_code, task_name, table_name, status
FROM model_task_definitions
ORDER BY display_order;
```

检查编码和时区：

```sql
SHOW server_encoding;
SHOW client_encoding;
SHOW timezone;
```

预期：

```text
server_encoding = UTF8
client_encoding = UTF8
timezone = UTC
```

检查当前账号和 Schema：

```sql
SELECT current_user;
SHOW search_path;
```

## 9. 启动后端

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app `
    --host 0.0.0.0 `
    --port 8080
```

检查服务：

```powershell
Invoke-RestMethod http://127.0.0.1:8080/health/ready
```

预期：

```json
{
  "status": "UP"
}
```

API 文档：

```text
http://127.0.0.1:8080/docs
```

## 10. 运行接口示例验证

```powershell
$env:ADMIN_STATIC_TOKEN="与后端启动配置相同的Token"
.\.venv\Scripts\python.exe .\examples\verify_api.py `
    --base-url http://127.0.0.1:8080
```

脚本将：

1. 通过内部接口导入首页模拟数据。
2. 导入场景、能力和模型任务榜单。
3. 调用全部公开页面接口。
4. 验证数据存在、排序正确且不返回 `rank` 字段。

成功时输出：

```text
示例验证全部通过
```

## 11. 动态榜单表验证

扩展场景或模型任务后，表数量会增加：

```sql
SELECT table_name
FROM information_schema.tables
WHERE table_schema = 'public'
  AND (
      table_name LIKE 'scenario_ranking_%'
      OR table_name LIKE 'model_task_ranking_%'
  )
ORDER BY table_name;
```

元数据中的 `table_name` 必须与实际物理表一致：

```sql
SELECT scenario_code, table_name
FROM scenario_definitions
WHERE status = 'ACTIVE';

SELECT task_code, table_name
FROM model_task_definitions
WHERE status = 'ACTIVE';
```

## 12. 常见问题

### `No module named 'psycopg'`

安装 PostgreSQL 可选依赖：

```powershell
python -m uv pip install --python .venv\Scripts\python.exe -e ".[postgresql]"
```

### `password authentication failed`

检查用户名和密码，并确认 `pg_hba.conf` 中存在匹配的数据库、用户和来源地址规则。

可以重置密码：

```sql
ALTER ROLE bankbench_user
    PASSWORD '新的高强度密码';
```

### `permission denied for schema public`

执行：

```sql
GRANT USAGE, CREATE ON SCHEMA public TO bankbench_user;
```

并确认数据库所有者：

```sql
SELECT datname, pg_get_userbyid(datdba) AS owner
FROM pg_database
WHERE datname = 'bankbench';
```

### `relation ... already exists`

初始化脚本只能用于空库，不要重复执行。后续结构变化应使用 Alembic 或版本化 SQL 迁移。

### `connection refused`

检查：

- PostgreSQL 服务是否启动。
- `listen_addresses` 和端口是否正确。
- 防火墙是否允许应用服务器访问。
- `pg_hba.conf` 是否允许该来源地址。

Windows 检查命令：

```powershell
Get-Service | Where-Object Name -Match postgresql
Get-NetTCPConnection -LocalPort 5432 -State Listen
```

### 动态创建场景或任务失败

确认应用账号拥有 `public` Schema 的 `USAGE` 和 `CREATE` 权限，并检查是否存在同名物理表或未完成的 `CREATING` 元数据。

## 13. 生产注意事项

- 初始化前备份数据库并确认目标为空库。
- 应用禁止使用 PostgreSQL 超级用户。
- 使用 SCRAM-SHA-256 密码认证和高强度密码。
- 数据库连接应启用 TLS。
- 通过防火墙和 `pg_hba.conf` 限制来源地址。
- 开启备份、WAL 归档、慢查询统计和监控。
- 根据 Uvicorn Worker 数量配置连接池，避免超过 PostgreSQL `max_connections`。
- 固定表后续变更使用 Alembic，禁止应用启动时自动初始化生产库。
- 定期执行备份恢复演练，并验证动态场景和任务榜单表全部恢复。
