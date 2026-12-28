from contextlib import contextmanager
import sqlite3
from pathlib import Path
from typing import Iterator

# 数据库文件路径（测试时可替换成临时路径，避免污染真实数据）
DB_PATH: Path = Path(__file__).parent / "study_tracker.db"


@contextmanager
def get_connection() -> Iterator[sqlite3.Connection]:
    """获取数据库连接：自动提交/回滚事务，用完自动关闭连接。"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    """程序启动时自动建表（如果表已存在则跳过）。"""
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                topic TEXT NOT NULL,
                minutes INTEGER NOT NULL,
                study_date TEXT NOT NULL
            )
            """
        )


# ======================== 示范函数：新增一条记录 ========================
def insert_record(topic: str, minutes: int, study_date: str) -> dict:
    """插入一条学习记录，并返回带自增 id 的完整记录字典。"""
    with get_connection() as conn:
        # 重要：必须用 ? 占位符传参（参数化查询），绝对不要用 f-string 拼 SQL（防止 SQL 注入）
        cursor = conn.execute(
            "INSERT INTO records (topic, minutes, study_date) VALUES (?, ?, ?)",
            (topic, minutes, study_date),
        )
        new_id = cursor.lastrowid
    return {
        "id": new_id,
        "topic": topic,
        "minutes": minutes,
        "study_date": study_date,
    }


# ======================== 你的 Step 3 动手任务区 ========================
# 提示：因为设置了 conn.row_factory = sqlite3.Row，
#       可以用 dict(row) 把一行查询结果转成普通 Python 字典！

# TODO 1: 查询记录列表（支持可选的按 topic 筛选）
def query_records(topic: str | None = None) -> list[dict]:
    with get_connection() as conn:
        if topic is None:
            cursor = conn.execute(
                "SELECT id, topic, minutes, study_date FROM records ORDER BY id ASC"
            )
        else:
            cursor = conn.execute(
                "SELECT id, topic, minutes, study_date FROM records WHERE topic = ? ORDER BY id ASC", (topic,)
            )
        rows = cursor.fetchall()
    return [dict(row) for row in rows]
        

# TODO 2: 按主题聚合统计（直接用 SQL 的 COUNT / SUM / GROUP BY 完成！）
def query_stats() -> dict:
    with get_connection() as conn:
        cursor = conn.execute(
            "SELECT topic, COUNT(*) AS cnt, SUM(minutes) AS total FROM records GROUP BY topic"
        )
        rows = cursor.fetchall()
        
        total_records = 0
        total_minutes = 0
        by_topic: dict[str, int] = {}

        for row in rows:
            total_records += row['cnt']
            total_minutes += row['total']
            by_topic[row['topic']] = row['total']
    return {
        "total_records": total_records,
        "total_minutes": total_minutes,
        "by_topic": by_topic
    }

# TODO 3: 按 id 删除记录（删除成功返回 True，id 不存在返回 False）
def remove_record(record_id: int) -> bool:
    with get_connection() as conn:
        cursor = conn.execute(
            "DELETE FROM records WHERE id = ?", (record_id,)
        )

    return cursor.rowcount > 0