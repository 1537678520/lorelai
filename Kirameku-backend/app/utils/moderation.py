"""评论/留言/说说内容风控：关键词黑名单 + 外链与联系方式识别。

设计原则：
1. 只做"明显是广告/诈骗/引流"的判定，正常的批评、讨论、技术词不误伤
2. 命中直接 **拒绝入库**（连待审核都不进），避免站长被垃圾内容淹没
3. 词表可热改：数据库 site_config 里 key = moderation_words 追加词，重启即生效
4. 举报而非拦截的场景（如有人身攻击但非广告）——交给人审，这里不处理
"""

import re

# ---- 内置词库：诈骗 / 引流 / 博彩 / 灰产 ----
BUILTIN = [
    # 加联系方式引流
    "加微信", "加微", "加vx", "加v信", "加v", "私聊我", "私我", "加qq", "加扣扣",
    "微信同号", "扫码加", "扫我", "加我好友", "拉你进群", "进群领", "群号",
    # 诈骗话术
    "日赚", "日入过", "月入过万", "躺赚", "稳赚", "包赚", "无门槛", "零投入",
    "带你飞", "带你赚钱", "内部渠道", "老师带单", "跟单", "刷单", "返利",
    "点赞返", "做任务返", "垫付", "先垫付", "解冻费", "保证金退",
    # 投资 / 币圈
    "炒币", "比特币暴富", "合约带单", "现货带单", "空投领取", "钱包助记词",
    "挖矿托管", "收益翻倍", "保本保息", "内幕消息",
    # 博彩 / 色情 / 灰产
    "博彩", "投注", "彩票计划", "时时彩", "六合彩", "澳门赌", "网赌",
    "小姐上门", "特殊服务", "约炮", "裸聊", "成人视频", "福利姬",
    # 盗号 / 金融诈骗
    "代开发票", "信用卡代还", "套现", "洗白征信", "征信修复", "花呗套",
    "贷款秒批", "无视征信", "黑户可做",
    # 灰产服务
    "代写代发", "网赚项目", "挂机赚钱", "点击广告赚钱", "试玩赚钱",
]

# ---- 允许多次出现的正常词（防止误伤，命中这些不算）----
WHITELIST = [
    "微信小程序", "微信支付", "微信群聊功能", "qq音乐", "微信群",
]

# ---- 联系方式正则 ----
PHONE = re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)")
QQ = re.compile(r"(?<![a-zA-Z0-9])[1-9]\d{4,10}(?![a-zA-Z0-9])")
WECHAT_ID = re.compile(r"(?i)(vx|wx|v信|威信|微信|qq|扣扣)\s*[:：]?\s*[a-zA-Z][-_a-zA-Z0-9]{5,19}")
URL = re.compile(r"https?://[^\s，。；！？、）】]+", re.I)
# 短链/明显灰产域名
BAD_DOMAINS = ("t.cn", "dwz.cn", "url.cn", "bit.ly", "suo.im", "y6y6", "vip5", "tbyt")

MAX_LINKS = 2          # 同一内容最多允许 2 个链接
MAX_LEN = 3000         # 超长内容直接拒（刷屏）


class Rejected(Exception):
    """内容风控拒绝"""

    def __init__(self, reason: str):
        self.reason = reason
        super().__init__(reason)


def _load_extra_words() -> list[str]:
    """从数据库读站长自定义词（site_config.key = moderation_words，逗号或换行分隔）"""
    try:
        from sqlmodel import Session, select

        from app.database import engine
        from app.models import SiteConfig

        with Session(engine) as s:
            row = s.exec(select(SiteConfig).where(SiteConfig.key == "moderation_words")).first()
            if not row or not row.value:
                return []
            return [w.strip() for w in re.split(r"[,，\n]", row.value) if w.strip()]
    except Exception:
        return []


def _norm(text: str) -> str:
    """归一化：去空白、全角转半角、常见变体字还原，防"加 微 信"这种绕过"""
    if not text:
        return ""
    t = text.lower()
    t = t.translate(
        str.maketrans(
            "０１２３４５６７８９ａｂｃｄｅｆｇｈｉｊｋｌｍｎｏｐｑｒｓｔｕｖｗｘｙｚ",
            "0123456789abcdefghijklmnopqrstuvwxyz",
        )
    )
    # 常见谐音/插入符号绕过
    for a, b in (("幺", "1"), ("⑴", "1"), ("威", "微"), ("薇", "微"), ("信号", "信")):
        t = t.replace(a, b)
    t = re.sub(r"[\s\-_*·.。,，、|/\\]+", "", t)
    return t


def check(text: str, *, kind: str = "comment") -> None:
    """检查内容，命中即抛 Rejected。kind 只用于区分场景（暂不影响规则）。"""
    raw = (text or "").strip()
    if len(raw) > MAX_LEN:
        raise Rejected("内容过长，请精简后再发")

    norm = _norm(raw)

    # 1) 站长自定义词 + 内置词
    for w in BUILTIN + _load_extra_words():
        nw = _norm(w)
        if nw and nw in norm:
            # 白名单豁免
            if any(_norm(x) in norm for x in WHITELIST):
                continue
            raise Rejected(f"内容含受限词：{w}")

    # 2) 链接数量 + 灰产短链
    links = URL.findall(raw)
    if len(links) > MAX_LINKS:
        raise Rejected("链接太多啦，最多 2 个")
    for u in links:
        low = u.lower()
        if any(d in low for d in BAD_DOMAINS):
            raise Rejected("包含可疑短链接")

    # 3) 手机号 / 微信号 / QQ（正文里贴联系方式 = 引流）
    if PHONE.search(norm):
        raise Rejected("请不要在评论里留手机号")
    if WECHAT_ID.search(norm):
        raise Rejected("请不要在评论里留微信/QQ")

    # 4) 纯数字串像 QQ：只在内容很短时判定，避免误伤代码/坐标
    if len(norm) < 40 and QQ.search(norm) and not re.search(r"[a-zA-Z]{3,}", norm):
        raise Rejected("疑似联系方式，已拦截")

    # 5) 重复刷屏：同一字符/词重复 8 次以上
    if re.search(r"(.{1,4})\1{7,}", norm):
        raise Rejected("内容重复刷屏")
