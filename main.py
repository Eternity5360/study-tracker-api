from datetime import date
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field, field_validator
from contextlib import asynccontextmanager
import db

@asynccontextmanager
async def lifespan(app: FastAPI):
    db.init_db()
    yield

app = FastAPI(
    title="学习记录器 API (W1)",
    description="8周冲刺 W1 项目： FastAPI + SQLite 持久化 + 自动化测试",
    version="0.2.0",
    lifespan=lifespan
)


# 1. 用 Pydantic 定义请求体结构（FastAPI 会自动校验输入，不合法自动返回 422）
class StudyRecordCreate(BaseModel):
    topic: str = Field(..., min_length=1, max_length=50, description="学习主题，例如 FastAPI")
    minutes: int = Field(..., gt=0, le=1440, description="学习时长（正整数，单位分钟）")
    study_date: date = Field(default_factory=date.today, description="学习日期，格式 YYYY-MM-DD")

    @field_validator("topic")
    @classmethod
    def strip_topic(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("topic 不能为空白字符")
        return cleaned


# 2. 定义响应体结构（明确告诉调用方和前端，接口一定返回这些字段）
class StudyRecordResponse(BaseModel):
    id: int
    topic: str
    minutes: int
    study_date: date


# 暂用内存列表保存数据（Step 3 会替换成 SQLite 数据库，实现重启不丢数据）
# records_db: list[dict] = []
# next_id: int = 1


# 3. 健康检查接口（后端标配，用来确认服务是否活着）
@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


# 4. 新增学习记录（POST 请求 + 201 状态码）
@app.post("/records", response_model=StudyRecordResponse, status_code=201)
def create_record(payload: StudyRecordCreate) -> dict:
    return db.insert_record(
        topic=payload.topic,
        minutes=payload.minutes,
        study_date=payload.study_date.isoformat(),
    )


# 5. 查询学习记录（支持可选的查询参数，例如 GET /records?topic=FastAPI）
@app.get("/records", response_model=list[StudyRecordResponse])
def list_records(
    topic: str | None = Query(default=None, description="按主题精确筛选（可选）"),
) -> list[dict]:
    return db.query_records(topic=topic)


# ======================== 你的 Step 2 动手任务区 ========================
# TODO 1: 实现按主题汇总统计接口 GET /stats
@app.get("/stats")
def get_stats() -> dict:
    return db.query_stats()
# TODO 2: 实现删除单条记录接口 DELETE /records/{record_id}
@app.delete("/records/{record_id}")
def delete_record(record_id: int) -> dict:
    deleted = db.remove_record(record_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="记录不存在")
    return {"deleted_id": record_id}
