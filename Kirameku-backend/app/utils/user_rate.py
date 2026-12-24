"""用户级限流：防单个 GitHub 账号刷屏、防新号批量投放广告。

两条规则（都在 comment / message / chatter 三个入口生效）：
1. 频率：同一 GitHub 账号 10 分钟内最多 3 条；5 分钟内最多 2 条（更细的突发限制）
2. 新号：账号首次出现在本站不足 24 小时，内容强制待审核（status 不改，但打标记）

计数落 PostgreSQL 表 user_post_rate，多 worker 与重启都不丢。
表建不出来时退化为内存计数（至少单进程有效）。
"""

import time
from collections import defaultdict

from fastapi import HTTPException
from sqlmodel import Session

_TABLE = "user_post_rate"
_READY = {"ok": False}
_MEM: dict[int, list[float]] = defaultdict(list)

# 规则：(窗口秒数, 允许条数, 提示语)
RULES = [
    (600, 3, "10 分钟内最多发 3 条，请稍后再试"),
    (300, 2, "5 分钟内最多发 2 条，请稍后再试"),
]

NEW_USER_HOURS = 24  # 首次出现不足 24 小时的账号，内容强制进待审核


def _ensure_table(session: Session) -> bool:
    if _READY["ok"]:
        return True
    try:
        session.connection().exec_driver_sql(
            f"CREATE TABLE IF NOT EXISTS {_TABLE} ("
            " id SERIAL PRIMARY KEY,"
            " github_user_id BIGINT NOT NULL,"
            " kind VARCHAR(16) NOT NULL,"
            " created_at TIMESTAMP NOT NULL DEFAULT NOW())"
        )
        session.connection().exec_driver_sql(
            f"CREATE INDEX IF NOT EXISTS idx_{_TABLE}_user ON {_TABLE} (github_user_id, created_at)"
        )
        session.commit()
        _READY["ok"] = True
        return True
    except Exception:
        session.rollback()
        return False


def _count(session: Session, uid: int, window: int) -> int:
    if _ensure_table(session):
        try:
            row = session.connection().exec_driver_sql(
                f"SELECT COUNT(*) FROM {_TABLE}"
                " WHERE github_user_id = %s AND created_at > NOW() - (%s || ' seconds')::interval",
                (uid, window),
            ).first()
            return int(row[0]) if row else 0
        except Exception:
            session.rollback()
    now = time.time()
    _MEM[uid] = [t for t in _MEM[uid] if t > now - window]
    return len(_MEM[uid])


def _record(session: Session, uid: int, kind: str) -> None:
    _MEM[uid].append(time.time())
    if _ensure_table(session):
        try:
            session.connection().exec_driver_sql(
                f"INSERT INTO {_TABLE} (github_user_id, kind) VALUES (%s, %s)", (uid, kind)
            )
            session.commit()
        except Exception:
            session.rollback()


def is_new_user(github_user) -> bool:
    """账号首次出现在本站不足 NEW_USER_HOURS 小时"""
    try:
        from datetime import datetime, timedelta

        created = getattr(github_user, "created_at", None)
        if not created:
            return False
        return datetime.now() - created < timedelta(hours=NEW_USER_HOURS)
    except Exception:
        return False


def guard(session: Session, github_user, kind: str) -> str:
    """发内容前调用。返回应使用的 status：新号为 pending，老用户为 None（沿用默认）。

    超频直接抛 429。
    """
    uid = getattr(github_user, "id", None)
    if not uid:
        raise HTTPException(401, "请先登录 GitHub")

    for window, limit, msg in RULES:
        if _count(session, uid, window) >= limit:
            raise HTTPException(
                status_code=429,
                detail=f"发言太频繁：{msg}",
                headers={"Retry-After": str(window)},
            )

    _record(session, uid, kind)
    # 不管新号老号都进待审核；这里返回新号标记，便于前台提示"已提交，等待审核"
    return "new" if is_new_user(github_user) else "normal"
