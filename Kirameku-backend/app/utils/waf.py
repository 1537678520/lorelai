"""应用层 WAF：拦截常见注入/扫描/越权探测特征。

放在最前面执行，命中即 400/403，不进入业务逻辑。
原则：只匹配"明显恶意"的组合，避免误伤正常内容（比如文章标题里出现 select）。
"""

import re
from urllib.parse import unquote

from fastapi import Request
from starlette.responses import JSONResponse

# ---- 规则：(名称, 正则, 命中后状态码) ----
RULES: list[tuple[str, re.Pattern, int]] = [
    # SQL 注释 + 关键字组合（单出现不拦，组合才拦）
    ("sqli-union", re.compile(r"union[\s/*]+select", re.I), 400),
    ("sqli-comment-stack", re.compile(r"(['\"])\s*(or|and)\s+['\"]?\d+['\"]?\s*=\s*['\"]?\d+", re.I), 400),
    ("sqli-sleep", re.compile(r"(sleep|pg_sleep|benchmark|waitfor\s+delay)\s*\(", re.I), 400),
    ("sqli-stacked", re.compile(r";\s*(drop|truncate|delete\s+from|insert\s+into|update\s+\w+\s+set)\b", re.I), 400),
    ("sqli-info", re.compile(r"information_schema|pg_catalog|load_file\s*\(|into\s+outfile", re.I), 400),
    # 目录/文件穿越
    ("traversal", re.compile(r"(\.\./|\.\.\\|%2e%2e/|/etc/passwd|/proc/self/environ)", re.I), 400),
    # 命令注入
    ("cmd-inject", re.compile(r"[;|]\s*(id|whoami|uname|cat\s+/|curl\s+|wget\s+|nc\s+-)", re.I), 400),
    ("shell-subst", re.compile(r"\$\([^)]*\)|`[^`]*(id|whoami|cat|curl)[^`]*`", re.I), 400),
    # 模板注入
    ("ssti", re.compile(r"\{\{\s*[\d'\"]*\s*(\*|\+)\s*[\d'\"]*\s*\}\}|\$\{jndi:", re.I), 400),
    # 常见扫描器与后门探测路径
    ("scanner-path", re.compile(
        r"/(wp-admin|wp-login|phpmyadmin|\.env|\.git/|config\.php|shell\.php|xmlrpc\.php"
        r"|\.DS_Store|cgi-bin/|actuator|manager/html|solr/|console/login)", re.I), 403),
    # 明显的 webshell 传参
    ("webshell-param", re.compile(r"(cmd|exec|shell|passthru|assert)\s*=\s*(ls|cat|whoami|id|dir)\b", re.I), 400),
]

# 这些路径本来就要放行给静态资源
SKIP_PREFIXES = ("/admin", "/uploads", "/static", "/_next", "/images", "/favicon")

MAX_QUERY_LEN = 2048
MAX_BODY_SCAN = 65536  # 只扫前 64KB


def _blocked(name: str, status: int) -> JSONResponse:
    return JSONResponse(
        {"detail": "请求被安全策略拦截", "rule": name},
        status_code=status,
    )


async def waf_middleware(request: Request, call_next):
    path = request.url.path
    if any(path.startswith(p) for p in SKIP_PREFIXES):
        return await call_next(request)

    # 1) 原始路径 + 解码后的 query 一起检查（双重编码也拦）
    raw_target = unquote(request.url.path + "?" + request.url.query)
    if len(request.url.query) > MAX_QUERY_LEN:
        return _blocked("query-too-long", 414)

    for name, pat, code in RULES:
        if pat.search(raw_target):
            return _blocked(name, code)

    # 2) POST/PUT 的 JSON 体只读前 64KB 做特征检查，读完重置以便下游继续读
    if request.method in ("POST", "PUT", "PATCH"):
        try:
            body = await request.body()
            if len(body) <= MAX_BODY_SCAN:
                text = unquote(body.decode("utf-8", "ignore"))
                for name, pat, code in RULES:
                    if pat.search(text):
                        return _blocked(name, code)
        except Exception:
            pass

    return await call_next(request)
