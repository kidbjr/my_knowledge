from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.auth import router as auth_router
from app.api.knowledge_base import router as kb_router
from app.api.qa_pair import router as qa_router
from app.api.search import router as search_router
from app.core.config import settings
from app.core.logging import setup_logging
from app.weaviate import init_schema

setup_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        init_schema()
    except Exception:
        import logging
        logging.getLogger("myknowledge").exception("Weaviate schema 初始化失败，请确认 Weaviate 服务已启动")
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

app.include_router(auth_router, prefix="/api/v1")
app.include_router(kb_router, prefix="/api/v1")
app.include_router(qa_router, prefix="/api/v1")
app.include_router(search_router, prefix="/api/v1")


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"code": -1, "message": f"服务器内部错误: {exc}", "data": None},
    )


@app.get("/api/health")
async def health():
    return {"status": "ok"}
