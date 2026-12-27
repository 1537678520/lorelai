from sqlmodel import Session, select
from fastapi import HTTPException

from app.models import Message, GitHubUser, CommunityUser
from app.schemas import MessageCreate
from app.utils.moderation import Rejected, check as content_check
from app.utils.sanitize import clean_text


def get_messages(
    session: Session,
    status: str | None = "approved",
    page: int = 1,
    size: int = 20,
) -> list[dict]:
    """获取留言列表（仅顶层），嵌套回复"""
    q = select(Message)
    if status:
        q = q.where(Message.status == status)
    q = q.where(Message.parent_id.is_(None))  # 只取顶层
    q = q.order_by(Message.created_at.desc())
    q = q.offset((page - 1) * size).limit(size)
    rows = list(session.exec(q).all())

    result = []
    for msg in rows:
        result.append(_message_to_dict(session, msg))
    return result


def get_message_count(session: Session, status: str | None = "approved") -> int:
    q = select(Message)
    if status:
        q = q.where(Message.status == status)
    q = q.where(Message.parent_id.is_(None))
    return len(list(session.exec(q).all()))


def create_message(
    session: Session,
    data: MessageCreate,
    github_user: GitHubUser | None = None,
    ip: str = "",
    community_user: CommunityUser | None = None,
) -> dict:
    """创建留言（GitHub 或站内账号登录）"""
    # 兼容旧路由：如果传入的 github_user 实际是社区账号，应只写社区外键
    if isinstance(github_user, CommunityUser):
        community_user = community_user or github_user
        github_user = None
    if not github_user and not community_user:
        raise HTTPException(401, "请先登录后留言")

    try:
        content_check(data.content, kind="message")
    except Rejected as e:
        raise HTTPException(400, f"留言未通过内容检查：{e.reason}")

    from app.utils.user_rate import guard as rate_guard
    rate_guard(session, github_user or community_user, "message")

    # 如果是回复，检查父留言是否存在
    if data.parent_id:
        parent = session.get(Message, data.parent_id)
        if not parent:
            raise HTTPException(404, "被回复的留言不存在")

    msg = Message(
        github_user_id=github_user.id if github_user else None,
        community_user_id=community_user.id if community_user else None,
        parent_id=data.parent_id,
        content=clean_text(data.content),
        ip=ip,
        status="pending",  # 待审核
    )
    session.add(msg)
    session.commit()
    session.refresh(msg)
    return _message_to_dict(session, msg)


def update_message_status(session: Session, msg_id: int, status: str) -> dict:
    msg = session.get(Message, msg_id)
    if not msg:
        raise HTTPException(404, "留言不存在")
    msg.status = status
    session.add(msg)
    session.commit()
    session.refresh(msg)
    return _message_to_dict(session, msg)


def delete_message(session: Session, msg_id: int):
    msg = session.get(Message, msg_id)
    if not msg:
        raise HTTPException(404, "留言不存在")
    session.delete(msg)
    session.commit()


def toggle_like(session: Session, msg_id: int, unlike: bool = False) -> dict:
    msg = session.get(Message, msg_id)
    if not msg:
        raise HTTPException(404, "留言不存在")
    msg.likes = max(0, msg.likes + (-1 if unlike else 1))
    session.add(msg)
    session.commit()
    session.refresh(msg)
    return _message_to_dict(session, msg)


def _message_to_dict(session: Session, msg: Message) -> dict:
    """将 Message 转为带 github_user 和 replies 的字典"""
    gh_user = session.get(GitHubUser, msg.github_user_id) if msg.github_user_id else None
    community = session.get(CommunityUser, msg.community_user_id) if getattr(msg, "community_user_id", None) else None

    # 获取回复
    replies_q = (
        select(Message)
        .where(Message.parent_id == msg.id)
        .where(Message.status == "approved")
        .order_by(Message.created_at.asc())
    )
    replies = list(session.exec(replies_q).all())

    return {
        "id": msg.id,
        "github_user_id": msg.github_user_id,
        "parent_id": msg.parent_id,
        "content": msg.content,
        "ip": msg.ip,
        "status": msg.status,
        "likes": msg.likes,
        "created_at": msg.created_at,
        "github_user": {
            "id": gh_user.id,
            "login": gh_user.login,
            "avatar": gh_user.avatar,
            "bio": gh_user.bio,
            "provider": "github",
        } if gh_user else ({
            "id": -community.id,
            "login": community.nickname or community.username,
            "avatar": community.avatar or "",
            "bio": community.bio or "",
            "provider": "community",
        } if community else None),
        "replies": [_message_to_dict(session, r) for r in replies],
    }
