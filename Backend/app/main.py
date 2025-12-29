"""
五矿ERP Agent 后端服务主入口
"""
import os
import sys

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from app.config import settings
from app.api.routes import router
from app.database.db import engine, Base
from app.database.init_data import init_all_data


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时：初始化数据库
    print("正在初始化数据库...")
    Base.metadata.create_all(bind=engine)

    # 检查是否需要初始化示例数据
    from app.database.db import SessionLocal
    from app.database.models import Material

    db = SessionLocal()
    try:
        if db.query(Material).count() == 0:
            print("数据库为空，正在初始化示例数据...")
            init_all_data()
        else:
            print("数据库已有数据，跳过初始化")
    finally:
        db.close()

    print(f"ERP Agent 服务已启动 - {settings.APP_NAME} v{settings.APP_VERSION}")

    yield

    # 关闭时
    print("服务正在关闭...")


# 创建FastAPI应用
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="五矿集团ERP智能助手API",
    lifespan=lifespan
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(router)


@app.get("/")
async def root():
    """根路由"""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "description": "五矿集团ERP智能助手",
        "docs_url": "/docs",
        "health_url": "/api/health"
    }


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )
