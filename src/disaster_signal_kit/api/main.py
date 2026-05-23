"""FastAPI 應用入口。"""

from fastapi import FastAPI

from disaster_signal_kit import __version__
from disaster_signal_kit.api.routes import router

app = FastAPI(
    title="DisasterSignalKit API",
    description=(
        "防災通報標準化與風險熱區分析 REST API。"
        "所有業務邏輯委派至 `disaster_signal_kit.services`。"
    ),
    version=__version__,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

app.include_router(router)
