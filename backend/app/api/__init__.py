from fastapi import APIRouter


api_router = APIRouter()


def _lazy_include():
    from .routes import auth, chat, vision, weather, gov, experts
    api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
    api_router.include_router(chat.router, prefix="/chat", tags=["chat"])
    api_router.include_router(vision.router, prefix="/vision", tags=["vision"])
    api_router.include_router(weather.router, prefix="/weather", tags=["weather"])
    api_router.include_router(gov.router, prefix="/gov", tags=["gov"])
    api_router.include_router(experts.router, prefix="/experts", tags=["experts"])


_lazy_include()

