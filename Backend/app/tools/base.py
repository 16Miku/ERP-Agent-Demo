"""
工具基类
定义所有ERP工具的通用接口
"""
from abc import ABC, abstractmethod
from typing import List, Dict, Any
from sqlalchemy.orm import Session


class BaseTool(ABC):
    """工具基类"""

    def __init__(self, db: Session):
        """
        初始化工具

        Args:
            db: 数据库会话
        """
        self.db = db

    @abstractmethod
    def get_functions_schema(self) -> List[Dict]:
        """
        获取工具函数的OpenAI Function格式定义

        Returns:
            函数定义列表
        """
        pass

    def _format_result(self, data: Any, message: str = "") -> Dict[str, Any]:
        """
        格式化返回结果

        Args:
            data: 数据内容
            message: 附加消息

        Returns:
            格式化的结果字典
        """
        return {
            "success": True,
            "message": message,
            "data": data
        }

    def _format_error(self, error: str) -> Dict[str, Any]:
        """
        格式化错误结果

        Args:
            error: 错误消息

        Returns:
            格式化的错误字典
        """
        return {
            "success": False,
            "error": error,
            "data": None
        }
