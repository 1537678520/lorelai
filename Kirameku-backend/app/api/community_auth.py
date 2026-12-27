from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Request, UploadFile, File
from jose import jwt
from pydantic import BaseModel, Field
from sqlmodel import Session, select

from app.config import ALGORITHM, SECRET_KEY
from app.deps import get_session
from app.models import CommunityUser
from app.utils.auth import create_token, hash_password, verify_password
from app.utils.safeguard import clear_fails, guard as auth_guard, record_fail
from app.api.upload import upload_image as save_upload

router = APIRouter(prefix="/api/auth/community", tags=["站内账号"])


class CommunityRegisterRequest(BaseModel):
    username: str = Field(min_length=3, max_length=30)
    password: str = Field(min_length=6, max_length=72)
    nickname: str = Field(default="", max_length=30)


class CommunityLoginRequest(BaseModel):
    username: str = Field(min_length=1, max_length=30)
    password: str = Field(min_length=1, max_length=72)


class CommunityProfileUpdate(BaseModel):
    nickname: str | None = Field(default=None, max_length=30)
    avatar: str | None = Field(default=None, max_length=500)
    bio: str | None = Field(default=None, max_length=500)


def community_token(user: CommunityUser) -> str:
    return create_token({"sub": str(user.id), "login": user.username, "type": "community"})


def _user_out(user: CommunityUser) -> dict:
    return {
        "id": user.id,
        "login": user.nickname or user.username,
        "avatar": user.avatar or "",
        "bio": user.bio or "",
        "username": user.username,
        "provider": "community",
    }


def _get_user(request: Request, session: Session) -> CommunityUser:
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        raise HTTPException(401, "未登录")
    try:
        payload = jwt.decode(auth[7:], SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("type") != "community":
            raise HTTPException(401, "请使用站内账号登录")
        user_id = int(payload["sub"])
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(401, "登录已过期，请重新登录")
    user = session.get(CommunityUser, user_id)
    if not user or user.status != "active":
        raise HTTPException(401, "账号不存在或未启用")
    return user


def get_community_user_optional(request: Request, session: Session) -> CommunityUser | None:
    """可选登录：未登录或令牌无效返回 None，供评论/说说评论复用。"""
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        return None
    try:
        payload = jwt.decode(auth[7:], SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("type") != "community":
            return None
        user = session.get(CommunityUser, int(payload["sub"]))
        return user if user and user.status == "active" else None
    except Exception:
        return None


@router.post("/register")
def register(data: CommunityRegisterRequest, session: Session = Depends(get_session)):
    username = data.username.strip()
    if len(username) < 3:
        raise HTTPException(400, "用户名至少 3 个字符")
    if not username.replace("_", "").replace("-", "").isalnum():
        raise HTTPException(400, "用户名只能包含字母、数字、下划线和短横线")
    if session.exec(select(CommunityUser).where(CommunityUser.username == username)).first():
        raise HTTPException(409, "用户名已存在")
    user = CommunityUser(
        username=username,
        nickname=(data.nickname or username).strip()[:30],
        hashed_password=hash_password(data.password),
        status="active",
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return {"code": 0, "message": "注册成功", "data": {"token": community_token(user), "user": _user_out(user)}}


@router.post("/login")
def login(data: CommunityLoginRequest, request: Request, session: Session = Depends(get_session)):
    auth_guard(session, request, "login", data.username)
    user = session.exec(select(CommunityUser).where(CommunityUser.username == data.username.strip())).first()
    if not user or not verify_password(data.password, user.hashed_password):
        record_fail(session, request, "login", data.username)
        raise HTTPException(401, "用户名或密码错误")
    if user.status != "active":
        raise HTTPException(403, "账号已被禁用")
    clear_fails(session, request, "login", data.username)
    return {"code": 0, "message": "登录成功", "data": {"token": community_token(user), "user": _user_out(user)}}


@router.post("/avatar")
async def upload_avatar(
    file: UploadFile = File(...),
    request: Request = None,
    session: Session = Depends(get_session),
):
    """社区账号上传头像：只允许已登录普通账号，保存后同步更新资料。"""
    user = _get_user(request, session)
    if file.content_type not in {"image/jpeg", "image/png", "image/webp", "image/gif"}:
        raise HTTPException(400, "头像仅支持 JPEG/PNG/WebP/GIF")
    result = await save_upload(file, {"sub": user.username})
    user.avatar = result["url"]
    session.add(user)
    session.commit()
    session.refresh(user)
    return {"code": 0, "message": "头像已更新", "data": _user_out(user)}


@router.get("/me")
def me(request: Request, session: Session = Depends(get_session)):
    return {"code": 0, "message": "success", "data": _user_out(_get_user(request, session))}


@router.put("/me")
def update_me(
    data: CommunityProfileUpdate,
    request: Request,
    session: Session = Depends(get_session),
):
    user = _get_user(request, session)
    if data.nickname is not None:
        user.nickname = data.nickname.strip()[:30] or user.username
    if data.avatar is not None:
        avatar = data.avatar.strip()
        # 只允许站内相对地址、http/https，以及默认空头像
        if avatar and not (avatar.startswith('/') or avatar.startswith('https://') or avatar.startswith('http://')):
            raise HTTPException(400, "头像地址无效")
        user.avatar = avatar[:500]
    if data.bio is not None:
        user.bio = data.bio.strip()[:500]
    session.add(user)
    session.commit()
    session.refresh(user)
    return {"code": 0, "message": "资料已更新", "data": _user_out(user)}
