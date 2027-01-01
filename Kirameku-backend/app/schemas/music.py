from datetime import datetime
from pydantic import BaseModel


class MusicSongCreate(BaseModel):
    title: str
    artist: str = ""
    cover: str = ""
    src: str = ""
    lrc_url: str = ""
    lrc_text: str = ""
    source: str = "upload"
    netease_id: str = ""
    published: bool = True
    sort: int = 0


class MusicSongUpdate(BaseModel):
    title: str | None = None
    artist: str | None = None
    cover: str | None = None
    src: str | None = None
    lrc_url: str | None = None
    lrc_text: str | None = None
    source: str | None = None
    netease_id: str | None = None
    published: bool | None = None
    sort: int | None = None


class MusicSongOut(BaseModel):
    id: int
    title: str
    artist: str
    cover: str
    src: str
    lrc_url: str
    lrc_text: str
    source: str
    netease_id: str
    published: bool
    sort: int
    created_at: datetime
    updated_at: datetime


class MusicPlaylistImport(BaseModel):
    playlist_id: str
    account_token: str = ""


class MusicSongPublic(BaseModel):
    id: str
    title: str
    artist: str
    cover: str
    src: str
    lrcUrl: str
