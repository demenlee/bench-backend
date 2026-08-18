# BankBench Backend

银行 AI 测评中心榜单后端，使用 Python 3.12、FastAPI 和 SQLAlchemy。

## 本地启动

```powershell
python -m uv venv --python 3.12 .venv
python -m uv pip install --python .venv\Scripts\python.exe -e ".[dev]"
Copy-Item .env.example .env
.venv\Scripts\bankbench.exe init-db
.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

默认地址：

- OpenAPI：`http://127.0.0.1:8000/docs`
- 存活检查：`http://127.0.0.1:8000/health/live`
- 就绪检查：`http://127.0.0.1:8000/health/ready`

内部接口使用：

```http
Authorization: Bearer <ADMIN_STATIC_TOKEN>
```

静态 Token 仅允许开发和测试环境。

## 数据库切换

通过 `DATABASE_URL` 选择数据库：

```env
DATABASE_URL=sqlite+pysqlite:///./data/bankbench.db
DATABASE_URL=mysql+pymysql://user:password@host:3306/bankbench?charset=utf8mb4
DATABASE_URL=postgresql+psycopg://user:password@host:5432/bankbench
```

安装对应驱动：

```powershell
python -m uv pip install --python .venv\Scripts\python.exe -e ".[mysql]"
python -m uv pip install --python .venv\Scripts\python.exe -e ".[postgresql]"
```

初始化命令只面向空数据库。生产环境执行前必须备份并确认 `DATABASE_URL`。

## 质量检查

```powershell
.venv\Scripts\python.exe -m pytest -q
.venv\Scripts\python.exe -m ruff check app tests
.venv\Scripts\python.exe -m mypy app
```

当前已实现全部公开查询接口、内部批量新增与软删除接口，以及场景和模型任务扩展建表接口。JWT、Redis 缓存和 Alembic 迁移将在生产接入阶段实现。

## 接口调用示例验证

服务启动后，可运行示例脚本。脚本会通过内部接口导入首页、场景、能力和任务模型榜单模拟数据，再调用全部页面查询接口验证数据及排序，并验证数据集、指标、工具及三个榜单软删除接口。删除目标统一通过 URL 查询参数传递，例如 `DELETE /backend/v2/datasets?id=1`：

```powershell
$env:ADMIN_STATIC_TOKEN="local-dev-secret"
.\.venv\Scripts\python.exe .\examples\verify_api.py
```

自定义服务地址：

```powershell
.\.venv\Scripts\python.exe .\examples\verify_api.py `
  --base-url http://127.0.0.1:8080 `
  --admin-token local-dev-secret
```

示例每次生成唯一数据名称，可以重复执行；用于删除验证的三条首页数据和三条榜单数据会被软删除，其余导入数据会保留在当前数据库中。
