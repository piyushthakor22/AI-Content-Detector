from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from typing import Optional
from app.detectors.text_detector import text_detector
from app.detectors.image_detector import image_detector
from app.detectors.audio_detector import audio_detector
from app.detectors.video_detector import video_detector
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post("/detect/text")
async def detect_text(text: str = Form(...)):
    try:
        return text_detector.detect(text)
    except Exception as e:
        logger.error(f"Text detection failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/detect/image")
async def detect_image(file: UploadFile = File(...)):
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Invalid image format.")
    
    try:
        content = await file.read()
        return image_detector.detect(content)
    except Exception as e:
        logger.error(f"Image detection failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/detect/audio")
async def detect_audio(file: UploadFile = File(...)):
    if not file.content_type.startswith("audio/"):
        raise HTTPException(status_code=400, detail="Invalid audio format.")
    
    try:
        content = await file.read()
        return audio_detector.detect(content)
    except Exception as e:
        logger.error(f"Audio detection failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/detect/video")
async def detect_video(file: UploadFile = File(...)):
    if not file.content_type.startswith("video/"):
        raise HTTPException(status_code=400, detail="Invalid video format.")
    
    try:
        content = await file.read()
        return video_detector.detect(content)
    except Exception as e:
        logger.error(f"Video detection failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Base router inclusion logic for main.py
api_router = router
