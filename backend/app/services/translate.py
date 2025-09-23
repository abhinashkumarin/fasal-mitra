import asyncio
from app.core.config import get_settings


class TranslationService:
    def __init__(self):
        self._loaded = False
        self._en_to_ml = None
        self._ml_to_en = None
        self._settings = get_settings()

    def _ensure_loaded(self):
        if self._loaded:
            return
        from transformers import pipeline
        self._en_to_ml = pipeline("translation", model=self._settings.translate_en_to_ml)
        self._ml_to_en = pipeline("translation", model=self._settings.translate_ml_to_en)
        self._loaded = True

    async def to_en(self, text: str, src_lang: str) -> str:
        if src_lang.startswith("en"):
            return text
        if src_lang.startswith("ml"):
            self._ensure_loaded()
            assert self._ml_to_en is not None
            out = await asyncio.to_thread(self._ml_to_en, text)
            return out[0]["translation_text"]
        return text

    async def from_en(self, text: str, tgt_lang: str) -> str:
        if tgt_lang.startswith("en"):
            return text
        if tgt_lang.startswith("ml"):
            self._ensure_loaded()
            assert self._en_to_ml is not None
            out = await asyncio.to_thread(self._en_to_ml, text)
            return out[0]["translation_text"]
        return text

