"""HTML 净化：对用户提交的内容做白名单清洗，防 XSS 与标签注入。

设计：
- 只保留"安全标签"（加粗、斜体、链接、代码、列表），其余一律转义成文本
- 所有属性走白名单，href 只允许 http/https/mailto
- 不依赖第三方库，避免引入供应链风险
- 与前端 React 的自动转义形成双层防御（即使前端漏了，这里已经清过）

用法：
    from app.utils.sanitize import clean_text, clean_rich
    safe = clean_text(content)      # 纯文本场景（评论、留言、说说）
    safe = clean_rich(content)      # 富文本场景（文章正文，允许少量标签）
"""

import html
import re

# 允许保留的标签（保守列表）
SAFE_TAGS = {
    "b", "strong", "i", "em", "u", "s", "br", "p",
    "ul", "ol", "li", "blockquote", "code", "pre",
    "a", "h1", "h2", "h3", "h4", "h5", "h6",
    "img",
}

# 自闭合标签
VOID_TAGS = {"br", "img", "hr"}

# 属性白名单（按标签）
ATTR_WHITELIST = {
    "a": {"href", "title"},
    "img": {"src", "alt", "width", "height"},
}

# 危险协议
BAD_SCHEMES = re.compile(r"^\s*(javascript|data|vbscript|file)\s*:", re.I)

# 标签/属性解析
TAG_RE = re.compile(r"<\s*/?\s*([a-zA-Z][a-zA-Z0-9]*)((?:\s+[^<>]*?)?)\s*/?\s*>", re.S)
ATTR_RE = re.compile(r"""([a-zA-Z_:][-a-zA-Z0-9_:.]*)\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s"'=<>`]+))""", re.S)


def _safe_attr(tag: str, name: str, value: str) -> str | None:
    """返回净化后的属性字符串，或 None 表示丢弃"""
    name = name.lower()
    allowed = ATTR_WHITELIST.get(tag, set())
    if name not in allowed:
        return None
    # 去掉所有 on* 事件属性（双保险，白名单已排除）
    if name.startswith("on"):
        return None
    v = html.unescape(value or "")
    if name in ("href", "src"):
        if BAD_SCHEMES.match(v):
            return None
        # 相对路径与 http(s)/mailto 放行
        if not re.match(r"^(https?:|mailto:|/|\.{0,2}/|#)", v, re.I):
            return None
    return f'{name}="{html.escape(v, quote=True)}"'


def clean_rich(text: str) -> str:
    """白名单净化：保留安全标签，其余一律转义。用于文章正文等富文本场景。"""
    if not text:
        return ""
    result = []
    pos = 0
    for m in TAG_RE.finditer(text):
        # 标签前的文本：直接转义
        result.append(html.escape(text[pos:m.start()], quote=False))
        raw = m.group(0)
        tm = re.match(r"<\s*(/?)\s*([a-zA-Z][a-zA-Z0-9]*)((?:\s+[^<>]*?)?)\s*/?\s*>", raw, re.S)
        if not tm:
            result.append(html.escape(raw, quote=False))
            pos = m.end()
            continue
        closing = tm.group(1) == "/"
        tag = tm.group(2).lower()
        if tag not in SAFE_TAGS:
            result.append(html.escape(raw, quote=False))   # 不在白名单 -> 转义显示
        elif closing:
            result.append(f"</{tag}>")
        else:
            kept = []
            for am in ATTR_RE.finditer(tm.group(3) or ""):
                a = _safe_attr(tag, am.group(1), am.group(2) or am.group(3) or am.group(4) or "")
                if a:
                    kept.append(a)
            if tag == "a":
                if not any(k.startswith("href=") for k in kept):
                    result.append(html.escape(raw, quote=False))
                    pos = m.end(); continue
                kept += ['rel="noopener noreferrer nofollow"', 'target="_blank"']
            if tag == "img" and not any(k.startswith("src=") for k in kept):
                result.append(html.escape(raw, quote=False))
                pos = m.end(); continue
            result.append(f"<{tag}{(' ' + ' '.join(kept)) if kept else ''}>")
        pos = m.end()
    result.append(html.escape(text[pos:], quote=False))
    return "".join(result)


def clean_text(text: str) -> str:
    """纯文本场景：把所有标签转义成可见文本，并去掉控制字符。
    用于评论、留言、说说内容——这些地方不该出现任何 HTML。
    """
    if not text:
        return ""
    # 去掉零宽与双向控制字符（防绕过与显示欺骗）
    text = re.sub(r"[\u200b-\u200f\u202a-\u202e\u2060-\u2064\ufeff]", "", text)
    # 转义所有 < > &，让标签原样显示
    return html.escape(text.strip(), quote=False)


def strip_dangerous(text: str) -> str:
    """最激进：直接删掉标签，只留文字（用于昵称、标题等短字段）"""
    if not text:
        return ""
    out = re.sub(r"<[^>]*>", "", text)
    return html.escape(out.strip(), quote=False)
