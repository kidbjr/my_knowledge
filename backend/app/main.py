import logging

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.admin import router as admin_router
from app.api.auth import router as auth_router
from app.api.document import router as doc_router
from app.api.knowledge_base import router as kb_router
from app.api.qa_pair import router as qa_router
from app.api.search import router as search_router
from app.api.user import router as user_router
from app.core.config import settings
from app.core.exceptions import MyKnowledgeError
from app.core.logging import setup_logging
from app.weaviate import init_schema

setup_logging()

_logger = logging.getLogger("myknowledge")


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        init_schema()
    except Exception:
        _logger.exception("Weaviate schema 初始化失败，请确认 Weaviate 服务已启动")
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(admin_router, prefix="/api/v1")
app.include_router(auth_router, prefix="/api/v1")
app.include_router(doc_router, prefix="/api/v1")
app.include_router(kb_router, prefix="/api/v1")
app.include_router(qa_router, prefix="/api/v1")
app.include_router(search_router, prefix="/api/v1")
app.include_router(user_router, prefix="/api/v1")


@app.exception_handler(MyKnowledgeError)
async def app_exception_handler(request: Request, exc: MyKnowledgeError):
    return JSONResponse(
        status_code=exc.status_code,
        content={"code": exc.code, "message": exc.message, "data": None},
    )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    _logger.exception("未处理的异常")
    return JSONResponse(
        status_code=500,
        content={
            "code": -1,
            "message": str(exc) if settings.DEBUG else "服务器内部错误",
            "data": None,
        },
    )


@app.get("/api/health")
async def health():
    return {"status": "ok"}
