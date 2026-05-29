from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router
from app.config import get_settings
from app.services.bible_service import get_bible_service
from app.services.rag_service import get_rag_service


@asynccontextmanager
async def lifespan(_: FastAPI):
    get_bible_service()
    get_rag_service()
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="GraceGuide API",
        description="Christianity-focused AI assistant with scripture grounding and safety",
        version="1.0.0",
        lifespan=lifespan,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(router, prefix="/api")
    return app


app = create_app()
