import asyncio
from typing import Tuple, List
from app.core.config import get_settings


class AIService:
    def __init__(self):
        self._loaded = False
        self._sbert = None
        self._generator = None
        self._settings = get_settings()

    def _ensure_loaded(self):
        if self._loaded:
            return
        # Import on demand to keep import-time light
        from transformers import pipeline
        from sentence_transformers import SentenceTransformer

        self._sbert = SentenceTransformer(self._settings.sbert_model_name)
        self._generator = pipeline(
            "text2text-generation",
            model=self._settings.llm_model_name,
            tokenizer=self._settings.llm_model_name,
        )
        self._loaded = True

    async def answer(self, text_en: str, context: dict | None = None) -> Tuple[str, float, List[str]]:
        self._ensure_loaded()
        assert self._generator is not None and self._sbert is not None

        prompt = self._build_prompt(text_en, context)
        result = await asyncio.to_thread(self._generator, prompt, max_new_tokens=256)
        out = result[0]["generated_text"] if isinstance(result, list) else str(result)

        # Confidence heuristic via SBERT similarity
        from sentence_transformers import util

        emb_in = self._sbert.encode(text_en, convert_to_tensor=True)
        emb_out = self._sbert.encode(out, convert_to_tensor=True)
        sim = float(util.cos_sim(emb_in, emb_out).cpu().item())
        confidence = max(0.0, min(1.0, (sim + 1) / 2)) * 100.0

        followups: list[str] = []
        if confidence < 80.0:
            followups = [
                "Share a clear photo of the affected area",
                "Provide crop age and recent pesticide/fertilizer usage",
                "Confirm irrigation schedule and soil type",
            ]

        return out, confidence, followups

    def _build_prompt(self, text_en: str, context: dict | None) -> str:
        wx = context.get("weather") if context else None
        wx_line = ""
        if wx:
            wx_line = f"Current weather: {wx.get('summary','')}, Temp: {wx.get('temperature','?')}C, Rain: {wx.get('rain','?')}mm. "
        system = (
            "You are an agriculture expert advisor. Provide concise, actionable, safe guidance. "
            "Ask for key missing details only if needed. Avoid PII."
        )
        return f"{system}\n{wx_line}Question: {text_en}\nAnswer:"

