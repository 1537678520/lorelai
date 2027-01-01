"""后台防护：登录/重置口令节流、安全响应头、请求体大小限制。

对照友站（hok-coach 后台）的防护思路做的本地实现：
- 那边用「服务端环境变量里的管理令牌 + 403 + 只存 sessionStorage」，
  我们用「bcrypt 密码 + JWT + 失败计数落库 + 429」，更适合多入口的博客后台。
"""

import time
from collections import defaultdict

from fastapi import HTTPException, Request
from sqlmodel import Session

# ------------------------------------------------------------------ 节流
# 三维计数：IP / 账号 / IP+账号，全部落 PostgreSQL，多 worker 与重启都不丢。
# 表建不出来时自动退化为进程内内存计数（至少单进程有效）。
_TABLE = "auth_fail"
_TABLE_READY = {"ok": False}
_MEM: dict[str, list[float]] = defaultdict(list)

# 规则：窗口秒数内允许的失败次数
RULES = {
    "login": {"window": 900, "max": 8, "msg": "登录失败次数过多，请 15 分钟后再试"},
    "reset": {"window": 900, "max": 5, "msg": "密保答案错误次数过多，请 15 分钟后再试"},
}


def _ensure_table(session: Session) -> bool:
    if _TABLE_READY["ok"]:
        return True
    try:
        session.connection().exec_driver_sql(
            f"CREATE TABLE IF NOT EXISTS {_TABLE} ("
            " id SERIAL PRIMARY KEY,"
            " scope VARCHAR(16) NOT NULL,"
            " subject VARCHAR(120) NOT NULL,"
            " created_at TIMESTAMP NOT NULL DEFAULT NOW())"
        )
        session.connection().exec_driver_sql(
            f"CREATE INDEX IF NOT EXISTS idx_{_TABLE}_subject ON {_TABLE} (scope, subject, created_at)"
        )
        session.commit()
        _TABLE_READY["ok"] = True
        return True
    except Exception:
        session.rollback()
        return False


def client_ip(request: Request) -> str:
    """取真实客户端 IP：优先 nginx 传来的 X-Forwarded-For 第一段。"""
    xff = request.headers.get("x-forwarded-for", "")
    if xff:
        return xff.split(",")[0].strip()
    real = request.headers.get("x-real-ip", "")
    if real:
        return real.strip()
    return request.client.host if request.client else "unknown"


def _subjects(request: Request, username: str, scope: str) -> list[str]:
    ip = client_ip(request)
    u = (username or "").strip().lower()[:64]
    subs = [f"ip:{ip}"]
    if u:
        subs.append(f"user:{u}")
        subs.append(f"pair:{ip}|{u}")
    return [f"{scope}:{s}" for s in subs]


def _count(session: Session, subject: str, window: int) -> int:
    if _ensure_table(session):
        try:
            row = session.connection().exec_driver_sql(
                f"SELECT COUNT(*) FROM {_TABLE}"
                " WHERE subject = %s AND created_at > NOW() - (%s || ' seconds')::interval",
                (subject, window),
            ).first()
            return int(row[0]) if row else 0
        except Exception:
            session.rollback()
    now = time.time()
    _MEM[subject] = [t for t in _MEM[subject] if t > now - window]
    return len(_MEM[subject])


def guard(session: Session, request: Request, scope: str, username: str = "") -> None:
    """在验证口令之前调用：超限直接 429，不泄露账号是否存在。"""
    rule = RULES[scope]
    for sub in _subjects(request, username, scope):
        if _count(session, sub, rule["window"]) >= rule["max"]:
            raise HTTPException(
                status_code=429,
                detail=rule["msg"],
                headers={"Retry-After": str(rule["window"])},
            )


def record_fail(session: Session, request: Request, scope: str, username: str = "") -> None:
    subs = _subjects(request, username, scope)
    now = time.time()
    for sub in subs:
        _MEM[sub].append(now)
    if _ensure_table(session):
        try:
            for sub in subs:
                session.connection().exec_driver_sql(
                    f"INSERT INTO {_TABLE} (scope, subject) VALUES (%s, %s)",
                    (scope, sub),
                )
            session.commit()
        except Exception:
            session.rollback()


def clear_fails(session: Session, request: Request, scope: str, username: str = "") -> None:
    subs = _subjects(request, username, scope)
    for sub in subs:
        _MEM.pop(sub, None)
    if _ensure_table(session):
        try:
            for sub in subs:
                session.connection().exec_driver_sql(
                    f"DELETE FROM {_TABLE} WHERE subject = %s", (sub,)
                )
            session.commit()
        except Exception:
            session.rollback()


# ------------------------------------------------------------------ 安全响应头
SECURITY_HEADERS = {
    # 后台禁止被别的站点 iframe 套住（防点击劫持）
    "X-Frame-Options": "SAMEORIGIN",
    # 禁止浏览器猜 MIME（防上传的 .txt 被当 JS 执行）
    "X-Content-Type-Options": "nosniff",
    # 跨站跳转不带 Referer，顺带防止后台地址外泄
    "Referrer-Policy": "strict-origin-when-cross-origin",
    # 后台页面不用摄像头/麦克风/定位
    "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
    "X-XSS-Protection": "0",
}

ADMIN_CSP = (
    "default-src 'self'; "
    "font-src 'self' data:; "
    "img-src 'self' data: blob: https:; "
    # 后台构建产物只用外链 CSS，这里保留 inline 是因为 element-plus 会注入样式
    "style-src 'self' 'unsafe-inline'; "
    # 关键：只允许同源脚本，任何注入的 <script> 都无法执行
    "script-src 'self'; "
    # 禁止内联事件处理器（onerror= 等），需配合 script-src 的 nonce，但已够挡住绝大多数
    "script-src-attr 'none'; "
    "connect-src 'self'; "
    "media-src 'self' https: blob:; "
    "frame-ancestors 'self'; "
    "base-uri 'self'; "
    "form-action 'self'; "
    "object-src 'none'; "
    "upgrade-insecure-requests"
)


def apply_security_headers(is_admin: bool, response) -> None:
    for k, v in SECURITY_HEADERS.items():
        response.headers.setdefault(k, v)
    # 后台页面收紧 CSP；接口和用户上传目录不加，避免误伤 svg/内联样式
    if is_admin:
        response.headers.setdefault("Content-Security-Policy", ADMIN_CSP)
        response.headers.setdefault("Cache-Control", "no-store")
