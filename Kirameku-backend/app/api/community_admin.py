from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select

from app.deps import get_current_user, get_session
from app.models import CommunityUser

router = APIRouter(prefix="/api/community/admin", tags=["注册账号管理"])


def _out(u: CommunityUser) -> dict:
    return {
        "id": u.id,
        "username": u.username,
        "nickname": u.nickname or u.username,
        "avatar": u.avatar or "",
        "bio": u.bio or "",
        "status": u.status,
        "created_at": u.created_at,
    }


@router.get("/users")
def list_community_users(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    session: Session = Depends(get_session),
    _: dict = Depends(get_current_user),
):
    rows = session.exec(select(CommunityUser).order_by(CommunityUser.created_at.desc()).offset((page - 1) * size).limit(size)).all()
    return [_out(u) for u in rows]


@router.get("/users/count")
def count_community_users(
    session: Session = Depends(get_session),
    _: dict = Depends(get_current_user),
):
    rows = session.exec(select(CommunityUser)).all()
    return {"count": len(rows)}


@router.put("/users/{user_id}/status")
def update_community_user_status(
    user_id: int,
    data: dict,
    session: Session = Depends(get_session),
    _: dict = Depends(get_current_user),
):
    user = session.get(CommunityUser, user_id)
    if not user:
        raise HTTPException(404, "注册账号不存在")
    status = str(data.get("status", "active"))
    if status not in {"active", "disabled"}:
        raise HTTPException(400, "无效的账号状态")
    user.status = status
    session.add(user)
    session.commit()
    return {"code": 0, "message": "更新成功"}
