"""
API请求/响应模型定义
"""
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from datetime import datetime


class ChatRequest(BaseModel):
    """聊天请求"""
    message: str = Field(..., description="用户消息", min_length=1)
    session_id: Optional[str] = Field(None, description="会话ID，不传则创建新会话")


class ChatResponse(BaseModel):
    """聊天响应"""
    reply: str = Field(..., description="Agent回复")
    session_id: str = Field(..., description="会话ID")
    tools_used: List[str] = Field(default=[], description="使用的工具列表")
    data: Optional[Dict[str, Any]] = Field(None, description="结构化数据")


class HistoryItem(BaseModel):
    """历史记录项"""
    id: int
    role: str
    content: str
    created_at: datetime
    tools_used: Optional[List[str]] = None


class HistoryResponse(BaseModel):
    """历史记录响应"""
    session_id: str
    messages: List[HistoryItem]
    total_count: int


class SessionInfo(BaseModel):
    """会话信息"""
    session_id: str
    created_at: datetime
    message_count: int
    last_message: Optional[str] = None


class SessionListResponse(BaseModel):
    """会话列表响应"""
    sessions: List[SessionInfo]
    total_count: int


class ErrorResponse(BaseModel):
    """错误响应"""
    error: str = Field(..., description="错误信息")
    detail: Optional[str] = Field(None, description="详细信息")


class WelcomeResponse(BaseModel):
    """欢迎消息响应"""
    message: str = Field(..., description="欢迎消息")
    features: List[str] = Field(default=[], description="功能列表")
