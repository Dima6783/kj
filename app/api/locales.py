from fastapi import APIRouter, HTTPException
from app.i18n import _load, SUPPORTED

router = APIRouter(prefix="/locales", tags=["locales"])


@router.get("/{lang}.json")
async def get_locale(lang: str):
    if lang not in SUPPORTED:
        raise HTTPException(404, "Unsupported locale")
    return _load(lang)
