# BankBench MySQL 数据库初始化指南

## 1. 环境要求

- MySQL 8.0.16 或更高版本，推荐 MySQL 8.0.29+。
- Python 3.10。
- 数据库字符集使用 `utf8mb4`。
- 数据库排序规则使用 `utf8mb4_0900_ai_ci`。
- 数据库和应用服务器时间统一使用 UTC。

初始化脚本是 `schema-mysql.sql`，仅用于全新的空数据库，不是可重复执行的迁移脚本。

## 2. 安装项目及 MySQL 驱动

```powershell
python -m uv venv --python 3.10 .venv
python -m uv pip install --python .venv\Scripts\python.exe -e ".[mysql]"
```

确认驱动安装成功：

```powershell
.\.venv\Scripts\python.exe -c "import pymysql; print(pymysql.__version__)"
```

## 3. 创建数据库和账号

先使用 MySQL 管理员账号登录：

```powershell
mysql -h 127.0.0.1 -P 3306 -u root -p
```

执行：

```sql
CREATE DATABASE bankbench
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_0900_ai_ci;

CREATE USER 'bankbench_user'@'%'
    IDENTIFIED BY '请替换为高强度密码';

GRANT SELECT, INSERT, UPDATE, DELETE,
      CREATE, DROP, ALTER, INDEX
ON bankbench.*
TO 'bankbench_user'@'%';

FLUSH PRIVILEGES;
```

如果应用与 MySQL 位于同一台服务器，建议将账号来源限制为本机：

```sql
CREATE USER 'bankbench_user'@'localhost'
    IDENTIFIED BY '请替换为高强度密码';
```

不要在生产环境使用 root 账号连接应用。当前服务支持扩展场景和模型任务时动态创建榜单表，因此运行账号需要 `CREATE`、`INDEX` 权限；失败补偿可能删除刚创建的空表，因此需要 `DROP` 权限。

## 4. 配置 `.env`

复制示例配置：

```powershell
Copy-Item .env.example .env
```

保留 MySQL 的 `DATABASE_URL`：

```env
APP_ENV=development
APP_NAME=BankBench

DATABASE_URL=mysql+pymysql://bankbench_user:请替换密码@127.0.0.1:3306/bankbench?charset=utf8mb4

AUTH_PROVIDER=static_token
ADMIN_STATIC_TOKEN=请替换为本地管理员Token

CACHE_TTL_SECONDS=60
DB_POOL_SIZE=10
DB_MAX_OVERFLOW=20
```

生产环境应设置：

```env
APP_ENV=production
```

但当前代码尚未接入正式 JWT 插件，生产环境不能使用 `static_token`，应完成内部身份系统接入后再部署。

如果密码包含 `@`、`:`、`/`、`#`、`?`、`%` 等字符，必须先进行 URL 编码。例如：

```powershell
.\.venv\Scripts\python.exe -c "from urllib.parse import quote_plus; print(quote_plus('原始密码'))"
```

## 5. 初始化数据库

### 推荐方式：使用项目初始化命令

确保 `.env` 中的 `DATABASE_URL` 指向刚创建的空数据库，然后执行：

```powershell
.\.venv\Scripts\python.exe -m app.cli init-db
```

成功输出：

```text
数据库初始化完成：mysql
```

该命令根据 `DATABASE_URL` 自动选择 `schema-mysql.sql`。

### 备选方式：直接执行 SQL

Linux/macOS：

```bash
mysql -h 127.0.0.1 -P 3306 -u bankbench_user -p bankbench < schema-mysql.sql
```

Windows 可以进入 MySQL 客户端后执行：

```sql
USE bankbench;
SOURCE D:/project/AI-project/bench-backend/schema-mysql.sql;
```

路径建议使用 `/`，避免 Windows 反斜杠转义问题。

## 6. 初始化内容

空库初始化后包含 21 张表：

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

## 7. 初始化结果检查

登录数据库：

```powershell
mysql -h 127.0.0.1 -P 3306 -u bankbench_user -p bankbench
```

检查表数量：

```sql
SELECT COUNT(*) AS table_count
FROM information_schema.tables
WHERE table_schema = 'bankbench';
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

检查字符集：

```sql
SELECT DEFAULT_CHARACTER_SET_NAME, DEFAULT_COLLATION_NAME
FROM information_schema.SCHEMATA
WHERE SCHEMA_NAME = 'bankbench';
```

预期为 `utf8mb4` 和 `utf8mb4_0900_ai_ci`。

## 8. 启动后端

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

API 文档地址：

```text
http://127.0.0.1:8080/docs
```

## 9. 运行接口示例验证

```powershell
$env:ADMIN_STATIC_TOKEN="与后端启动配置相同的Token"
.\.venv\Scripts\python.exe .\examples\verify_api.py `
    --base-url http://127.0.0.1:8080
```

脚本将：

1. 调用内部接口导入首页模拟数据。
2. 导入场景、能力和模型任务榜单。
3. 调用全部公开页面接口。
4. 验证数据、排序和响应字段。

成功时输出：

```text
示例验证全部通过
```

## 10. 常见问题

### `No module named 'pymysql'`

安装 MySQL 可选依赖：

```powershell
python -m uv pip install --python .venv\Scripts\python.exe -e ".[mysql]"
```

### `Access denied for user`

检查用户名、密码、账号来源地址和授权范围：

```sql
SHOW GRANTS FOR 'bankbench_user'@'%';
```

### `Unknown collation: utf8mb4_0900_ai_ci`

当前 MySQL 版本过旧。升级到 MySQL 8.0，不建议直接修改为旧版字符集后继续部署。

### `Table ... already exists`

初始化脚本只能用于空库。不要对已经初始化的数据库重复运行。后续变更应使用 Alembic 或版本化 SQL 迁移。

### 中文数据乱码

确认：

- 数据库字符集为 `utf8mb4`。
- `DATABASE_URL` 包含 `charset=utf8mb4`。
- MySQL 客户端连接使用 UTF-8。

### 健康检查返回失败

依次检查：

1. MySQL 服务是否启动并监听配置端口。
2. 应用服务器是否可以连接 MySQL。
3. 数据库名称和账号权限是否正确。
4. 初始化脚本是否已执行完成。
5. 应用日志中的数据库连接错误。

## 11. 生产注意事项

- 初始化前执行数据库备份并确认目标是空库。
- 使用独立应用账号和高强度密码。
- 限制 MySQL 网络访问来源，不直接暴露公网。
- MySQL Server、应用服务器和连接会话统一使用 UTC。
- 开启 TLS 连接、慢查询日志、备份和监控。
- 根据 Worker 数量配置连接池，确保总连接数不超过 MySQL `max_connections`。
- 不要在应用启动时自动初始化或修改生产数据库结构。
