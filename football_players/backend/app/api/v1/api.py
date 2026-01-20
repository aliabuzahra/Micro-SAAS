from fastapi import APIRouter
from app.api.v1.endpoints import auth, matches, ratings, venues, users

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(matches.router, prefix="/matches", tags=["matches"])
api_router.include_router(ratings.router, prefix="/ratings", tags=["ratings"])
api_router.include_router(venues.router, prefix="/venues", tags=["venues"])
api_router.include_router(users.router, prefix="/users", tags=["users"])

