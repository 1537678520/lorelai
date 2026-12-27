from datetime import datetime
from pydantic import BaseModel, field_validator


class PostCreate(BaseModel):
    title: str
    slug: str
    description: str = ""
    content: str = ""
    cover: str = ""
    category_id: int | None = None
    tags: list[str] = []
    status: str = "draft"
    is_pinned: bool = False
    reading_time: int = 0
    word_count: int = 0

    @field_validator("reading_time", "word_count", mode="before")
    @classmethod
    def coerce_int(cls, v):
        if v is None or v == "":
            return 0
        try:
            return max(0, int(v))
        except (TypeError, ValueError):
            return 0


class PostUpdate(BaseModel):
    title: str | None = None
    slug: str | None = None
    description: str | None = None
    content: str | None = None
    cover: str | None = None
    category_id: int | None = None
    tags: list[str] | None = None
    status: str | None = None
    is_pinned: bool | None = None
    reading_time: int | None = None
    word_count: int | None = None

    @field_validator("reading_time", "word_count", mode="before")
    @classmethod
    def coerce_optional_int(cls, v):
        if v is None or v == "":
            return None
        try:
            return max(0, int(v))
        except (TypeError, ValueError):
            return None


class PostOut(BaseModel):
    id: int
    title: str
    slug: str
    description: str
    cover: str
    category: str = ""
    tags: list[str] = []
    status: str
    is_pinned: bool
    views: int
    likes: int
    word_count: int
    reading_time: int
    published_at: datetime | None
    created_at: datetime
    updated_at: datetime


class PostDetail(PostOut):
    content: str
