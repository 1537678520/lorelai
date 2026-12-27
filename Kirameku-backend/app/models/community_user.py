from datetime import datetime
from typing import Optional
from sqlmodel import SQLModel, Field


class CommunityUser(SQLModel, table=True):
    """站内注册账号，可与 GitHub OAuth 账号一起评论。"""

    __tablename__ = "community_user"

    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(unique=True, index=True, max_length=50)
    nickname: str = Field(default="", max_length=50)
    hashed_password: str = Field(max_length=128)
    avatar: str = Field(default="", max_length=500)
    github_user_id: Optional[int] = Field(default=None, foreign_key="github_user.id", index=True)
    bio: str = Field(default="", max_length=500)
    status: str = Field(default="active", max_length=20, index=True)
    created_at: datetime = Field(default_factory=datetime.now)
