from datetime import datetime
from typing import Optional
from sqlmodel import SQLModel, Field


class MusicSong(SQLModel, table=True):
    __tablename__ = "music_song"

    id: Optional[int] = Field(default=None, primary_key=True)
    title: str = Field(max_length=200)
    artist: str = Field(default="", max_length=200)
    cover: str = Field(default="", max_length=1000)
    src: str = Field(default="", max_length=1000)
    lrc_url: str = Field(default="", max_length=1000)
    lrc_text: str = Field(default="")
    source: str = Field(default="upload", max_length=30)
    netease_id: str = Field(default="", max_length=100)
    published: bool = Field(default=True)
    sort: int = Field(default=0)
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
