"""
API路由定义
"""
import uuid
import json
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from datetime import datetime

from app.database.db import get_db
from app.database.models import ChatHistory
from app.agent.erp_agent import ERPAgent
from app.agent.prompts import WELCOME_MESSAGE
from .schemas import (
    ChatRequest, ChatResponse, HistoryResponse, HistoryItem,
    SessionListResponse, SessionInfo, WelcomeResponse, ErrorResponse
)


router = APIRouter(prefix="/api", tags=["ERP Agent"])

# 存储Agent实例（简单的内存存储，生产环境应使用Redis等）
agent_sessions: dict = {}


def get_or_create_agent(session_id: str, db: Session) -> ERPAgent:
    """获取或创建Agent实例"""
    if session_id not in agent_sessions:
        agent_sessions[session_id] = ERPAgent(db)
    return agent_sessions[session_id]


@router.get("/welcome", response_model=WelcomeResponse)
async def get_welcome():
    """获取欢迎消息"""
    return WelcomeResponse(
        message=WELCOME_MESSAGE,
        features=[
            "库存查询",
            "订单管理",
            "供应商查询",
            "数据分析",
            "审批查询"
        ]
    )


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest, db: Session = Depends(get_db)):
    """
    与Agent对话

    Args:
        request: 聊天请求
        db: 数据库会话

    Returns:
        Agent响应
    """
    try:
        # 获取或创建会话ID
        session_id = request.session_id or str(uuid.uuid4())

        # 获取Agent实例
        agent = get_or_create_agent(session_id, db)

        # 保存用户消息
        user_history = ChatHistory(
            session_id=session_id,
            role="user",
            content=request.message
        )
        db.add(user_history)

        # 调用Agent
        result = await agent.chat(request.message)

        # 保存Agent回复
        assistant_history = ChatHistory(
            session_id=session_id,
            role="assistant",
            content=result["reply"],
            tools_used=json.dumps(result.get("tools_used", []), ensure_ascii=False),
            data=json.dumps(result.get("data"), ensure_ascii=False) if result.get("data") else None
        )
        db.add(assistant_history)
        db.commit()

        return ChatResponse(
            reply=result["reply"],
            session_id=session_id,
            tools_used=result.get("tools_used", []),
            data=result.get("data")
        )

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/history/{session_id}", response_model=HistoryResponse)
async def get_history(
    session_id: str,
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db)
):
    """
    获取会话历史

    Args:
        session_id: 会话ID
        limit: 返回记录数限制
        db: 数据库会话

    Returns:
        历史记录列表
    """
    try:
        history = db.query(ChatHistory).filter(
            ChatHistory.session_id == session_id
        ).order_by(ChatHistory.created_at).limit(limit).all()

        messages = []
        for h in history:
            tools_used = None
            if h.tools_used:
                try:
                    tools_used = json.loads(h.tools_used)
                except:
                    pass

            messages.append(HistoryItem(
                id=h.id,
                role=h.role,
                content=h.content,
                created_at=h.created_at,
                tools_used=tools_used
            ))

        return HistoryResponse(
            session_id=session_id,
            messages=messages,
            total_count=len(messages)
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/history/{session_id}")
async def delete_history(session_id: str, db: Session = Depends(get_db)):
    """
    删除会话历史

    Args:
        session_id: 会话ID
        db: 数据库会话
    """
    try:
        # 删除数据库记录
        db.query(ChatHistory).filter(
            ChatHistory.session_id == session_id
        ).delete()
        db.commit()

        # 删除Agent实例
        if session_id in agent_sessions:
            del agent_sessions[session_id]

        return {"message": "会话已删除", "session_id": session_id}

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/sessions", response_model=SessionListResponse)
async def list_sessions(
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """
    获取会话列表

    Args:
        limit: 返回记录数限制
        db: 数据库会话

    Returns:
        会话列表
    """
    try:
        from sqlalchemy import func, distinct

        # 查询会话统计
        session_stats = db.query(
            ChatHistory.session_id,
            func.min(ChatHistory.created_at).label("created_at"),
            func.count(ChatHistory.id).label("message_count"),
            func.max(ChatHistory.content).label("last_message")
        ).group_by(ChatHistory.session_id).order_by(
            func.max(ChatHistory.created_at).desc()
        ).limit(limit).all()

        sessions = []
        for stat in session_stats:
            sessions.append(SessionInfo(
                session_id=stat.session_id,
                created_at=stat.created_at,
                message_count=stat.message_count,
                last_message=stat.last_message[:50] + "..." if len(stat.last_message or "") > 50 else stat.last_message
            ))

        return SessionListResponse(
            sessions=sessions,
            total_count=len(sessions)
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/reset/{session_id}")
async def reset_session(session_id: str, db: Session = Depends(get_db)):
    """
    重置会话

    Args:
        session_id: 会话ID
        db: 数据库会话
    """
    try:
        # 重置Agent
        if session_id in agent_sessions:
            agent_sessions[session_id].reset()

        return {"message": "会话已重置", "session_id": session_id}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# 健康检查
@router.get("/health")
async def health_check():
    """健康检查接口"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "service": "ERP Agent Backend"
    }
