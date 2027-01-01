import uuid
from io import BytesIO
from pathlib import Path

import oss2
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from PIL import Image

from app.deps import get_current_user
from app.config import (
    OSS_ACCESS_KEY_ID,
    OSS_ACCESS_KEY_SECRET,
    OSS_BUCKET_NAME,
    OSS_ENDPOINT,
    OSS_CUSTOM_DOMAIN,
    OSS_PREFIX,
    USE_LOCAL_STORAGE,
)

router = APIRouter(prefix="/api/upload", tags=["上传"])

# SVG 可从后台传（会单独加 CSP/沙箱），但不允许匿名路径直出可执行脚本
ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp", "image/gif"}
AUDIO_TYPES = {"audio/mpeg", "audio/mp3", "audio/wav", "audio/x-wav", "audio/ogg", "audio/flac", "audio/x-flac", "audio/aac", "audio/mp4"}
SVG_TYPE = "image/svg+xml"
MAX_SIZE = 10 * 1024 * 1024  # 10MB
MAX_AUDIO_SIZE = 50 * 1024 * 1024  # 50MB

# 本地存储目录：<backend>/uploads，已由 main.py 挂载到 /uploads
LOCAL_UPLOAD_DIR = Path(__file__).resolve().parent.parent.parent / "uploads"
LOCAL_UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


def _get_bucket():
    auth = oss2.Auth(OSS_ACCESS_KEY_ID, OSS_ACCESS_KEY_SECRET)
    return oss2.Bucket(auth, OSS_ENDPOINT, OSS_BUCKET_NAME)


@router.post("/image")
async def upload_image(
    file: UploadFile = File(...),
    _: dict = Depends(get_current_user),
):
    if file.content_type not in ALLOWED_TYPES | {SVG_TYPE}:
        raise HTTPException(400, f"不支持的文件类型: {file.content_type}")
    if file.content_type == SVG_TYPE:
        blob = (await file.read())
        lowered = blob.lower()
        # 拒绝带脚本/外链的 SVG（后台图可以放，但不允许当网页执行）
        if b"<script" in lowered or b"onload" in lowered or b"javascript:" in lowered:
            raise HTTPException(400, "SVG 里不允许包含脚本")
        await file.seek(0)

    content = await file.read()
    if len(content) > MAX_SIZE:
        raise HTTPException(400, "文件大小不能超过 10MB")

    # 检测方向
    orientation = "landscape"
    try:
        img = Image.open(BytesIO(content))
        w, h = img.size
        orientation = "landscape" if w >= h else "portrait"
    except Exception:
        pass

    ext = file.filename.split(".")[-1] if file.filename and "." in file.filename else "webp"
    filename = f"{uuid.uuid4().hex}.{ext}"

    # ---- 本地存储：不配置 OSS 也能传图 ----
    if USE_LOCAL_STORAGE:
        (LOCAL_UPLOAD_DIR / filename).write_bytes(content)
        # 走 Nginx /uploads/ 反代，返回相对路径即可
        return {"url": f"/uploads/{filename}", "orientation": orientation}

    # ---- 阿里云 OSS ----
    oss_key = f"{OSS_PREFIX}{filename}"
    bucket = _get_bucket()
    bucket.put_object(oss_key, content)

    url = f"{OSS_CUSTOM_DOMAIN}/{oss_key}"
    return {"url": url, "orientation": orientation}


@router.post("/audio")
async def upload_audio(
    file: UploadFile = File(...),
    _: dict = Depends(get_current_user),
):
    ctype = (file.content_type or "").lower()
    ext = file.filename.rsplit(".", 1)[-1].lower() if file.filename and "." in file.filename else ""
    if ctype not in AUDIO_TYPES and ext not in {"mp3", "wav", "ogg", "flac", "aac", "m4a"}:
        raise HTTPException(400, f"不支持的文件类型: {file.content_type}")
    content = await file.read()
    if len(content) > MAX_AUDIO_SIZE:
        raise HTTPException(400, "音频文件不能超过 50MB")
    filename = f"music_{uuid.uuid4().hex}.{ext or 'mp3'}"
    if USE_LOCAL_STORAGE:
        (LOCAL_UPLOAD_DIR / filename).write_bytes(content)
        return {"url": f"/uploads/{filename}", "size": len(content)}
    oss_key = f"{OSS_PREFIX}music/{filename}"
    bucket = _get_bucket()
    bucket.put_object(oss_key, content)
    return {"url": f"{OSS_CUSTOM_DOMAIN}/{oss_key}", "size": len(content)}
