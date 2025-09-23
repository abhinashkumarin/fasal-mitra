from fastapi import APIRouter, UploadFile, File, HTTPException, Request, Depends
from app.services.vision import VisionService
from app.services.translate import TranslationService
from app.db.session import get_db
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.attachment import Attachment
from app.models.query import Query
from app.models.user import User
import os


router = APIRouter()
vision = VisionService()
translator = TranslationService()


@router.post("/analyze")
async def analyze_image(request: Request, image: UploadFile = File(...), language: str = "ml", query_id: int | None = None, db: AsyncSession = Depends(get_db)):
    sess_user = request.session.get("user")
    if not sess_user:
        raise HTTPException(status_code=401, detail="Unauthorized")
    user = await db.get(User, sess_user["id"])  # type: ignore[index]
    if not user:
        raise HTTPException(status_code=401, detail="Unauthorized")

    os.makedirs("app/static/uploads", exist_ok=True)
    file_path = os.path.join("app/static/uploads", image.filename)
    with open(file_path, "wb") as f:
        f.write(await image.read())

    diagnosis_en = await vision.diagnose(file_path)
    diagnosis_out = await translator.from_en(diagnosis_en, tgt_lang=language)

    query: Query | None = None
    if query_id:
        query = await db.get(Query, query_id)
    if not query:
        query = Query(user_id=user.id, title="Photo diagnosis", language=language)
        db.add(query)
        await db.flush()

    attach = Attachment(query_id=query.id, user_id=user.id, file_path=file_path, file_type=image.content_type or "image/jpeg")
    db.add(attach)
    await db.commit()

    return {"diagnosis": diagnosis_out, "query_id": query.id, "file_url": f"/static/uploads/{image.filename}"}

