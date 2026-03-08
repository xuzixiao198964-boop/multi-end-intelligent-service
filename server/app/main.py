"""
Multi-End Intelligent Service - Server
Ubuntu 24.04 x86_64, FastAPI.
API + 手机端静态资源同端口 8000。
"""
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from app.api import requests, devices, health, ws_pc, auth
from app.core.config import settings
from app.middleware.log import log_requests

app = FastAPI(
    title="Multi-End Intelligent Service",
    description="Phone -> Server -> API/PC -> Result + Debug feedback",
    version="0.1.0",
)

app.add_middleware(CORSMiddleware, allow_origins=settings.CORS_ORIGINS, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
app.middleware("http")(log_requests)

app.include_router(health.router, prefix="/health", tags=["health"])
app.include_router(auth.router, prefix="/api/v1", tags=["auth"])
app.include_router(requests.router, prefix="/api/v1/requests", tags=["requests"])
app.include_router(devices.router, prefix="/api/v1/devices", tags=["devices"])
app.include_router(ws_pc.router, tags=["ws"])

# 调试接口必须在 /{path:path} 之前注册，否则会被 SPA 的 catch-all 先匹配
@app.get("/ping")
def ping():
    return "ok"


@app.get("/debug-static")
def debug_static():
    s = Path(__file__).resolve().parents[1] / "static"
    return {"static_dir": str(s), "exists": s.is_dir(), "index_ok": (s / "index.html").is_file() if s.is_dir() else False}

# 手机端静态资源（构建后放在 server/static，由安装脚本从 mobile-web/dist 复制）
# parents[0]=app, parents[1]=server 根目录
_STATIC = Path(__file__).resolve().parents[1] / "static"
if _STATIC.is_dir() and (_STATIC / "index.html").is_file():
    _assets_dir = _STATIC / "assets"
    if _assets_dir.is_dir():
        app.mount("/assets", StaticFiles(directory=_assets_dir), name="assets")

    @app.get("/", response_class=FileResponse)
    def _root():
        return FileResponse(_STATIC / "index.html")

    @app.get("/{path:path}", response_class=FileResponse)
    def _spa(path: str):
        if path.startswith(("api/", "health", "docs", "openapi", "ws/")):
            from fastapi.responses import JSONResponse
            return JSONResponse(content={"detail": "Not Found"}, status_code=404)
        p = (_STATIC / path).resolve()
        if p.is_file() and str(p).startswith(str(_STATIC.resolve())):
            return FileResponse(p)
        return FileResponse(_STATIC / "index.html")
else:
    @app.get("/")
    def root():
        return {"service": "multi-end-intelligent-service", "docs": "/docs"}
