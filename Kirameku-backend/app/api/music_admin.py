from fastapi import APIRouter, Depends
from sqlmodel import Session

from app.deps import get_session, get_current_user
from app.schemas.music import MusicSongCreate, MusicSongUpdate, MusicSongOut, MusicPlaylistImport
from app.services import music_service

router = APIRouter(prefix="/api/music", tags=["音乐管理"])


@router.get("", response_model=list[MusicSongOut])
def list_music(
    session: Session = Depends(get_session),
):
    return music_service.list_songs(session, include_all=True)


@router.post("", response_model=MusicSongOut)
def create_music(
    data: MusicSongCreate,
    session: Session = Depends(get_session),
    _: dict = Depends(get_current_user),
):
    return music_service.create_song(session, data)


@router.get("/default")
def default_music():
    """前台首曲：命に嫌われている（使用 Next.js 的网易云兼容接口）。"""
    return music_service.get_default_song()


@router.put("/{song_id}", response_model=MusicSongOut)
def update_music(
    song_id: int,
    data: MusicSongUpdate,
    session: Session = Depends(get_session),
    _: dict = Depends(get_current_user),
):
    return music_service.update_song(session, song_id, data)


@router.delete("/{song_id}")
def delete_music(
    song_id: int,
    session: Session = Depends(get_session),
    _: dict = Depends(get_current_user),
):
    music_service.delete_song(session, song_id)
    return {"ok": True}


@router.get("/public")
def public_music(session: Session = Depends(get_session)):
    return music_service.list_public_songs(session)


@router.post("/import/playlist")
async def import_music_playlist(
    data: MusicPlaylistImport,
    session: Session = Depends(get_session),
    _: dict = Depends(get_current_user),
):
    return await music_service.import_netease_playlist(session, data.playlist_id)
