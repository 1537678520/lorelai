from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel
from sqlmodel import Session, select

from app.deps import get_session
from app.models import User
from app.schemas import LoginRequest
from app.config import ACCESS_TOKEN_EXPIRE_HOURS
from app.deps import get_current_user
from app.utils.auth import verify_password, create_token, hash_password
from app.utils.safeguard import guard, record_fail, clear_fails

router = APIRouter(prefix="/api/auth", tags=["认证"])


@router.post("/login")
def login(req: LoginRequest, request: Request, session: Session = Depends(get_session)):
    # 先过限流闸门：超限直接 429，不再比对密码，避免边猜边泄账号是否存在
    guard(session, request, "login", req.username)
    user = session.exec(select(User).where(User.username == req.username)).first()
    if not user or not verify_password(req.password, user.hashed_password):
        record_fail(session, request, "login", req.username)
        raise HTTPException(status_code=401, detail="用户名或密码错误")
    clear_fails(session, request, "login", req.username)

    token = create_token({"sub": user.username, "admin": user.is_admin})
    expires = datetime.utcnow() + timedelta(hours=ACCESS_TOKEN_EXPIRE_HOURS)

    return {
        "code": 0,
        "message": "success",
        "data": {
            "accessToken": token,
            "refreshToken": "",
            "expires": expires.isoformat(),
            "avatar": user.avatar or "",
            "username": user.username,
            "nickname": user.nickname or user.username,
            "roles": ["admin"] if user.is_admin else [],
            "permissions": ["*:*:*"] if user.is_admin else [],
        },
    }


@router.get("/me")
def me(user: dict = Depends(get_current_user), session: Session = Depends(get_session)):
    username = user.get("sub")
    db_user = session.exec(select(User).where(User.username == username)).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="用户不存在")
    return {
        "code": 0,
        "message": "success",
        "data": {
            "avatar": db_user.avatar or "",
            "username": db_user.username,
            "nickname": db_user.nickname or db_user.username,
            "email": db_user.email or "",
            "description": db_user.bio or "",
            "phone": db_user.phone or "",
            "security_question": db_user.security_question or "",
            "has_security_answer": bool(db_user.security_answer_hash),
            "roles": ["admin"] if db_user.is_admin else [],
            "permissions": ["*:*:*"] if db_user.is_admin else [],
        },
    }


@router.put("/me")
def update_me(
    data: dict,
    user: dict = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    username = user.get("sub")
    db_user = session.exec(select(User).where(User.username == username)).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="用户不存在")
    if "nickname" in data:
        db_user.nickname = data["nickname"]
    if "email" in data:
        db_user.email = data["email"]
    if "bio" in data or "description" in data:
        db_user.bio = data.get("bio") or data.get("description") or ""
    if "avatar" in data:
        db_user.avatar = data["avatar"]
    if "phone" in data:
        db_user.phone = (data["phone"] or "")[:20]
    if "security_question" in data:
        db_user.security_question = (data["security_question"] or "")[:200]
        # 问题清空时，答案一起清掉
        if not db_user.security_question:
            db_user.security_answer_hash = ""
    if data.get("security_answer"):
        db_user.security_answer_hash = hash_password(str(data["security_answer"]).strip().lower())
    # 改密码：需要提供新密码，可选校验旧密码
    if data.get("new_password"):
        new_pw = str(data["new_password"])
        if len(new_pw) < 6:
            raise HTTPException(status_code=400, detail="新密码至少 6 位")
        old_pw = data.get("old_password")
        if old_pw and not verify_password(old_pw, db_user.hashed_password):
            raise HTTPException(status_code=400, detail="原密码不正确")
        db_user.hashed_password = hash_password(new_pw)
    db_user.updated_at = datetime.now()
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    return {"code": 0, "message": "更新成功"}


class ResetByAnswerRequest(BaseModel):
    username: str
    answer: str
    new_password: str


@router.get("/security-question/{username}")
def get_security_question(username: str, session: Session = Depends(get_session)):
    """找回密码第一步：取密保问题（不泄漏答案）"""
    db_user = session.exec(select(User).where(User.username == username)).first()
    if not db_user or not db_user.security_question:
        raise HTTPException(status_code=404, detail="该账号未设置密保问题")
    return {
        "code": 0,
        "message": "success",
        "data": {"question": db_user.security_question},
    }


@router.post("/reset-by-answer")
def reset_by_answer(req: ResetByAnswerRequest, request: Request, session: Session = Depends(get_session)):
    """用密保答案重置密码（答案不区分大小写、忽略首尾空格）"""
    # 先过限流闸门，再判断账号是否存在，避免 404/429 差异泄露账号状态
    guard(session, request, "reset", req.username)
    db_user = session.exec(select(User).where(User.username == req.username)).first()
    if not db_user or not db_user.security_answer_hash:
        raise HTTPException(status_code=404, detail="该账号未设置密保答案")
    if not req.answer.strip():
        raise HTTPException(status_code=400, detail="答案不能为空")
    if len(req.new_password) < 6:
        raise HTTPException(status_code=400, detail="新密码至少 6 位")
    if not verify_password(req.answer.strip().lower(), db_user.security_answer_hash):
        record_fail(session, request, "reset", req.username)
        raise HTTPException(status_code=400, detail="答案不正确")
    clear_fails(session, request, "reset", req.username)
    db_user.hashed_password = hash_password(req.new_password)
    db_user.updated_at = datetime.now()
    session.add(db_user)
    session.commit()
    return {"code": 0, "message": "密码已重置，请用新密码登录"}
