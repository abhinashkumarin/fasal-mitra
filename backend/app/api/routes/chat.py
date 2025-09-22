from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.session import get_db
from app.models.user import User
from app.models.message import Message
from app.models.query import Query
from app.services.ai import AIService
from app.services.translate import TranslationService
from app.services.weather import WeatherService
from app.core.config import get_settings


router = APIRouter()
settings = get_settings()
ai_service = AIService()
translator = TranslationService()
weather = WeatherService()


class ChatRequest(BaseModel):
    text: str
    language: str = "ml"  # Malayalam default
    location: str | None = None
    query_id: int | None = None


@router.post("/message")
async def post_message(body: ChatRequest, request: Request, db: AsyncSession = Depends(get_db)):
    sess_user = request.session.get("user")
    if not sess_user:
        raise HTTPException(status_code=401, detail="Unauthorized")

    user = await db.get(User, sess_user["id"])  # type: ignore[index]
    if not user:
        raise HTTPException(status_code=401, detail="Unauthorized")

    # Translate to English for processing if needed
    text_en = await translator.to_en(body.text, src_lang=body.language)

    # Weather/context
    wx = None
    if body.location:
        wx = await weather.get_current(body.location)

    # Get AI answer
    answer_en, confidence, followups = await ai_service.answer(text_en, context={"weather": wx})

    # Translate back to user's language
    answer_out = await translator.from_en(answer_en, tgt_lang=body.language)

    # Persist query/thread
    query: Query | None = None
    if body.query_id:
        query = await db.get(Query, body.query_id)
    if not query:
        query = Query(user_id=user.id, title=body.text[:100], language=body.language, location=body.location)
        db.add(query)
        await db.flush()

    msg_user = Message(user_id=user.id, query_id=query.id, role="user", content=body.text, language=body.language)
    db.add(msg_user)

    msg_ai = Message(user_id=user.id, query_id=query.id, role="assistant", content=answer_out, language=body.language)
    db.add(msg_ai)

    await db.commit()

    return {
        "answer": answer_out,
        "confidence": confidence,
        "followups": followups,
        "query_id": query.id,
    }

