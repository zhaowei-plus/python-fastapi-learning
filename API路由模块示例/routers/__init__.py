from fastapi import APIRouter

from .book import book_router
from .user import user_router
from .movie import movie_router

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(user_router, tags=["用户模块"])
api_router.include_router(book_router, tags=["图书模块"])
api_router.include_router(movie_router, tags=["电影模块"])