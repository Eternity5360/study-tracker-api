from pathlib import Path
import pytest
from fastapi.testclient import TestClient

import db
import main


@pytest.fixture
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """
    每次运行一条 test_ 函数前，自动切换到一个全新的临时 SQLite 文件，
    确保测试互不干扰，也不会弄脏项目里的 study_tracker.db。
    """
    test_db = tmp_path / "test_study_tracker.db"
    monkeypatch.setattr(db, "DB_PATH", test_db)
    with TestClient(main.app) as c:
        yield c


# ======================== 示范测试 1～3 ========================
def test_health(client: TestClient):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok"}


def test_create_and_list_records(client: TestClient):
    # 新增两条记录（注意 topic 两端空格会被自动 strip）
    r1 = client.post("/records", json={"topic": " Python ", "minutes": 60, "study_date": "2026-12-28"})
    r2 = client.post("/records", json={"topic": "SQL", "minutes": 30, "study_date": "2026-12-28"})

    assert r1.status_code == 201
    assert r1.json()["topic"] == "Python"
    assert r2.status_code == 201

    # 查全部
    all_res = client.get("/records")
    assert all_res.status_code == 200
    assert len(all_res.json()) == 2

    # 按主题筛选
    py_res = client.get("/records", params={"topic": "Python"})
    assert py_res.status_code == 200
    assert len(py_res.json()) == 1
    assert py_res.json()[0]["topic"] == "Python"


def test_invalid_record_returns_422(client: TestClient):
    # 时长为负数 -> 422
    r_neg = client.post("/records", json={"topic": "Python", "minutes": -10})
    assert r_neg.status_code == 422

    # 主题全为空格 -> 422
    r_blank = client.post("/records", json={"topic": "   ", "minutes": 30})
    assert r_blank.status_code == 422


# ======================== 你的 Step 4 动手任务区 ========================
# TODO 1: 写测试 test_stats_empty_and_grouped(client: TestClient)
def test_stats_empty_and_grouped(client: TestClient):
    empty_res = client.get("/stats")
    assert empty_res.status_code == 200
    assert empty_res.json() == {"total_records": 0, "total_minutes": 0, "by_topic": {}}

    client.post("/records", json={"topic": "Python", "minutes": 60})
    client.post("/records", json={"topic": "SQL", "minutes": 45})
    client.post("/records", json={"topic": "Python", "minutes": 30})

    res = client.get("/stats")
    assert res.status_code == 200
    assert res.json() == {
        "total_records": 3,
        "total_minutes": 135,
        "by_topic": {"Python": 90, "SQL": 45}
    }

# TODO 2: 写测试 test_delete_record_and_404(client: TestClient)
def test_delete_record_and_404(client: TestClient):
    created = client.post("/records", json={"topic": "FastAPI", "minutes": 40})
    record_id = created.json()["id"]

    del_res = client.delete(f"/records/{record_id}")
    assert del_res.status_code == 200
    assert del_res.json() == {"deleted_id": record_id}

    del_again = client.delete(f"/records/{record_id}")
    assert del_again.status_code == 404