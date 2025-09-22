from fastapi import APIRouter, Depends, HTTPException, Request
from starlette.responses import RedirectResponse, JSONResponse
from authlib.integrations.starlette_client import OAuth
from app.core.config import get_settings
from app.db.session import get_db
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.user import User, UserRole


router = APIRouter()
settings = get_settings()

oauth = OAuth()
if settings.google_client_id and settings.google_client_secret:
    oauth.register(
        name="google",
        client_id=settings.google_client_id,
        client_secret=settings.google_client_secret,
        server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
        client_kwargs={"scope": "openid email profile"},
    )


@router.get("/login/google")
async def login_google(request: Request):
    if "google" not in oauth:
        raise HTTPException(status_code=503, detail="Google OAuth not configured")
    redirect_uri = f"{settings.oauth_redirect_base_url}/api/auth/callback/google"
    return await oauth.google.authorize_redirect(request, redirect_uri)


@router.get("/callback/google")
async def auth_callback(request: Request, db: AsyncSession = Depends(get_db)):
    if "google" not in oauth:
        raise HTTPException(status_code=503, detail="Google OAuth not configured")
    token = await oauth.google.authorize_access_token(request)
    userinfo = token.get("userinfo") or {}
    email = userinfo.get("email")
    name = userinfo.get("name", "User")
    picture = userinfo.get("picture")
    if not email:
        raise HTTPException(status_code=400, detail="Email not found in Google profile")

    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()
    if not user:
        user = User(email=email, name=name, picture_url=picture, role=UserRole.farmer)
        db.add(user)
        await db.commit()
        await db.refresh(user)

    request.session["user"] = {"id": user.id, "email": user.email, "name": user.name, "role": user.role.value}
    # Redirect to frontend
    return RedirectResponse(url="http://localhost:5173/")


@router.post("/logout")
async def logout(request: Request):
    request.session.clear()
    return JSONResponse({"ok": True})


@router.get("/me")
async def me(request: Request):
    return request.session.get("user")


@router.post("/dev-login")
async def dev_login(request: Request, db: AsyncSession = Depends(get_db)):
    """Development-only login when Google OAuth is not configured."""
    if settings.environment != "development":
        raise HTTPException(status_code=400, detail="Dev login disabled")
    email = "farmer@example.com"
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()
    if not user:
        user = User(email=email, name="Farmer Dev", role=UserRole.farmer)
        db.add(user)
        await db.commit()
        await db.refresh(user)
    request.session["user"] = {"id": user.id, "email": user.email, "name": user.name, "role": user.role.value}
    return {"ok": True, "user": request.session["user"]}

