from datetime import datetime
from sqlmodel import Session, select
from fastapi import HTTPException

from app.models.music import MusicSong
from app.schemas.music import MusicSongCreate, MusicSongUpdate


def list_songs(session: Session, include_all: bool = True) -> list[MusicSong]:
    stmt = select(MusicSong).order_by(MusicSong.sort, MusicSong.id)
    if not include_all:
        stmt = stmt.where(MusicSong.published == True)
    return list(session.exec(stmt).all())


def list_public_songs(session: Session) -> list[dict]:
    rows = list_songs(session, include_all=False)
    return [
        {
            "id": str(r.id),
            "title": r.title,
            "artist": r.artist or "未知歌手",
            "cover": r.cover or "",
            "src": r.src or "",
            "lrcUrl": r.lrc_url or "",
        }
        for r in rows
        if r.src
    ]


def get_song(session: Session, song_id: int) -> MusicSong:
    song = session.get(MusicSong, song_id)
    if not song:
        raise HTTPException(status_code=404, detail="歌曲不存在")
    return song


def create_song(session: Session, data: MusicSongCreate) -> MusicSong:
    song = MusicSong(**data.model_dump())
    session.add(song)
    session.commit()
    session.refresh(song)
    return song


def update_song(session: Session, song_id: int, data: MusicSongUpdate) -> MusicSong:
    song = get_song(session, song_id)
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(song, key, value)
    song.updated_at = datetime.now()
    session.add(song)
    session.commit()
    session.refresh(song)
    return song


def delete_song(session: Session, song_id: int):
    song = get_song(session, song_id)
    session.delete(song)
    session.commit()


async def import_netease_playlist(session: Session, playlist_id: str) -> dict:
    """通过 Next.js 的现有 Meting 接口导入网易云歌单，写入本地歌曲表。"""
    import httpx

    playlist_id = str(playlist_id).strip()
    if not playlist_id:
        raise HTTPException(status_code=400, detail="请输入网易云歌单 ID")
    url = f"http://127.0.0.1:3000/api/music?id={playlist_id}"
    try:
        async with httpx.AsyncClient(timeout=120.0) as client:
            resp = await client.get(url)
        if resp.status_code >= 400:
            raise HTTPException(status_code=502, detail="获取网易云歌单失败")
        songs = resp.json()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"获取网易云歌单失败: {e}")

    if not isinstance(songs, list):
        raise HTTPException(status_code=502, detail="网易云歌单返回格式异常")
    imported = 0
    for item in songs:
        if not isinstance(item, dict):
            continue
        netease_id = str(item.get("id") or "")
        title = str(item.get("title") or "未知歌曲")
        src = str(item.get("src") or "")
        if not src:
            continue
        existing = session.exec(
            select(MusicSong).where(MusicSong.netease_id == netease_id)
        ).first()
        if existing:
            continue
        song = MusicSong(
            title=title,
            artist=str(item.get("artist") or ""),
            cover=str(item.get("cover") or ""),
            src=src,
            lrc_url=str(item.get("lrcUrl") or ""),
            source="netease",
            netease_id=netease_id,
            published=True,
            sort=1000 + imported,
        )
        session.add(song)
        imported += 1
    session.commit()
    return {"imported": imported, "total": len(songs), "playlist_id": playlist_id}


def get_default_song() -> list[dict]:
    """固定默认首曲《命に嫌われている》。"""
    return [
        {
            "id": "2623481920",
            "title": "命に嫌われている",
            "artist": "宵崎奏",
            "cover": "https://p3.music.126.net/GaEmddxyTQ8uM3c7tJ5hKg==/109951170646756588.jpg?param=300y300",
            "src": "https://api.injahow.cn/meting/?server=netease&type=url&id=2623481920",
        }
    ]
