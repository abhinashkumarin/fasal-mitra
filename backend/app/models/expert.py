from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import Integer, String, JSON, ForeignKey
from app.db.session import Base


class ExpertProfile(Base):
    __tablename__ = "expert_profiles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), unique=True, index=True)
    specialties: Mapped[str] = mapped_column(String(256), default="")
    languages: Mapped[str] = mapped_column(String(64), default="ml,en")
    meta: Mapped[dict | None] = mapped_column(JSON, nullable=True)

