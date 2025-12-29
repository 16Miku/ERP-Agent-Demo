"""
配置管理模块
"""
import os
from pathlib import Path
from typing import Optional
from pydantic_settings import BaseSettings
from functools import lru_cache

# 获取项目根目录（Backend目录）
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

# 确保data目录存在
DATA_DIR.mkdir(parents=True, exist_ok=True)

# 数据库文件路径 - 转换为正斜杠格式（SQLite URL要求）
DB_PATH = str(DATA_DIR / "erp.db").replace("\\", "/")


class Settings(BaseSettings):
    """应用配置"""

    # 应用配置
    APP_NAME: str = "五矿ERP Agent"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True

    # API配置
    API_PREFIX: str = "/api"

    # 数据库配置 - 使用绝对路径（正斜杠格式）
    DATABASE_URL: str = f"sqlite:///{DB_PATH}"

    # OpenAI兼容API配置
    OPENAI_API_KEY: str = ""
    OPENAI_API_BASE: str = "https://api.openai.com/v1"
    OPENAI_MODEL_NAME: str = "gpt-4"

    # LLM配置
    LLM_TEMPERATURE: float = 0.7
    LLM_MAX_TOKENS: int = 2000

    # CORS配置
    CORS_ORIGINS: list = ["http://localhost:5173", "http://localhost:3000", "http://127.0.0.1:5173"]

    class Config:
        env_file = str(BASE_DIR / ".env")
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    """获取配置单例"""
    return Settings()


settings = get_settings()
