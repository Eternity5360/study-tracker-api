# Study Tracker API（学习记录器后端服务）

基于 **FastAPI + Pydantic + SQLite + pytest** 实现的 RESTful 后端服务，支持学习记录的增删查、按主题筛选、SQL 分组聚合统计与数据持久化。

## 技术栈
- **Web 框架**：FastAPI + Uvicorn
- **参数校验与序列化**：Pydantic v2
- **数据持久化**：SQLite（参数化查询防 SQL 注入 + 上下文管理器事务控制）
- **自动化测试**：pytest + FastAPI TestClient（`tmp_path` 临时库隔离测试）

## 接口一览

| 方法 | 路径 | 说明 | 状态码 |
|---|---|---|---|
| `GET` | `/health` | 服务健康检查 | `200` |
| `POST` | `/records` | 新增学习记录（自动校验主题非空、时长为正整数） | `201` / `422` |
| `GET` | `/records` | 查询全部记录，支持 `?topic=Python` 按主题筛选 | `200` |
| `GET` | `/stats` | 返回总记录数、总学习时长及各主题时长汇总 | `200` |
| `DELETE` | `/records/{record_id}` | 按 ID 删除指定记录，不存在时返回明确错误 | `200` / `404` |

## 项目结构

```text
w01_study_tracker_api/
├── main.py            # FastAPI 路由层、Pydantic 模型与生命周期初始化
├── db.py              # SQLite 数据访问层（建表、CRUD、GROUP BY 聚合）
├── test_main.py       # pytest 接口自动化测试（独立临时数据库隔离）
├── requirements.txt   # 项目依赖清单
└── .gitignore         # 忽略虚拟环境、缓存与本地数据库文件
```

## 快速启动

```bash
# 1. 创建并激活虚拟环境（推荐 Python 3.12）
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1

# 2. 安装依赖
pip install -r requirements.txt

# 3. 启动服务
uvicorn main:app --reload
```

启动后访问交互式 API 文档：http://127.0.0.1:8000/docs

## 运行自动化测试

```bash
pytest -v
```
