import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .config import get_settings
from .database import close_database
from .routers import health, organizations
settings=get_settings()
logging.basicConfig(level=settings.log_level, format="%(asctime)s %(levelname)s %(name)s %(message)s")
@asynccontextmanager
async def lifespan(_: FastAPI):
    yield
    await close_database()
app=FastAPI(title="Revenue Leak Auditor API",version="0.1.0",description="M1 workspace API",docs_url="/docs" if settings.app_env!="production" else None,redoc_url=None,openapi_url="/openapi.json" if settings.app_env!="production" else None,lifespan=lifespan)
app.add_middleware(CORSMiddleware,allow_origins=settings.cors_origins,allow_credentials=True,allow_methods=["GET","POST","OPTIONS"],allow_headers=["Authorization","Content-Type","X-Request-ID"])
app.include_router(health.router)
app.include_router(organizations.router)
@app.get("/")
async def root(): return {"service":"revenue-leak-auditor-api","version":"0.1.0"}
