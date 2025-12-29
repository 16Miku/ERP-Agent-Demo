"""
ERP Agent 核心类
实现意图识别、任务规划和工具调用
"""
import json
from datetime import datetime
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session

from .llm_client import LLMClient, llm_client
from .prompts import SYSTEM_PROMPT, WELCOME_MESSAGE
from app.tools import InventoryTool, OrderTool, SupplierTool, AnalysisTool


class ERPAgent:
    """ERP Agent 核心类"""

    def __init__(self, db: Session, llm: LLMClient = None):
        """
        初始化Agent

        Args:
            db: 数据库会话
            llm: LLM客户端，默认使用全局客户端
        """
        self.db = db
        self.llm = llm or llm_client

        # 初始化工具
        self.tools = {
            "inventory": InventoryTool(db),
            "order": OrderTool(db),
            "supplier": SupplierTool(db),
            "analysis": AnalysisTool(db),
        }

        # 对话历史
        self.messages: List[Dict[str, str]] = []

        # 初始化系统消息
        self._init_system_message()

    def _init_system_message(self):
        """初始化系统消息"""
        system_message = SYSTEM_PROMPT.format(
            current_time=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )
        self.messages = [{"role": "system", "content": system_message}]

    def get_tools_schema(self) -> List[Dict]:
        """获取所有工具的OpenAI Function格式定义"""
        tools_schema = []

        for tool_name, tool in self.tools.items():
            for func_schema in tool.get_functions_schema():
                tools_schema.append({
                    "type": "function",
                    "function": func_schema
                })

        return tools_schema

    async def chat(self, user_message: str) -> Dict[str, Any]:
        """
        处理用户消息

        Args:
            user_message: 用户消息

        Returns:
            响应结果字典
        """
        # 添加用户消息
        self.messages.append({"role": "user", "content": user_message})

        # 获取工具定义
        tools_schema = self.get_tools_schema()

        # 调用LLM
        response = await self.llm.async_chat(
            messages=self.messages,
            tools=tools_schema if tools_schema else None
        )

        # 处理工具调用
        tools_used = []
        tool_data = {}

        if response.get("tool_calls"):
            # 执行工具调用
            tool_results = await self._execute_tool_calls(response["tool_calls"])
            tools_used = [tc["function"]["name"] for tc in response["tool_calls"]]

            # 将工具结果添加到消息中
            self.messages.append({
                "role": "assistant",
                "content": response.get("content") or "",
                "tool_calls": [
                    {
                        "id": tc["id"],
                        "type": "function",
                        "function": {
                            "name": tc["function"]["name"],
                            "arguments": json.dumps(tc["function"]["arguments"])
                        }
                    }
                    for tc in response["tool_calls"]
                ]
            })

            for tc, result in zip(response["tool_calls"], tool_results):
                self.messages.append({
                    "role": "tool",
                    "tool_call_id": tc["id"],
                    "content": json.dumps(result, ensure_ascii=False)
                })
                tool_data[tc["function"]["name"]] = result

            # 获取最终回复
            final_response = await self.llm.async_chat(messages=self.messages)
            reply = final_response.get("content", "")
        else:
            reply = response.get("content", "")

        # 添加助手回复到历史
        self.messages.append({"role": "assistant", "content": reply})

        return {
            "reply": reply,
            "tools_used": tools_used,
            "data": tool_data if tool_data else None
        }

    async def _execute_tool_calls(self, tool_calls: List[Dict]) -> List[Any]:
        """
        执行工具调用

        Args:
            tool_calls: 工具调用列表

        Returns:
            工具执行结果列表
        """
        results = []

        for tc in tool_calls:
            func_name = tc["function"]["name"]
            arguments = tc["function"]["arguments"]

            # 解析工具名和方法名
            parts = func_name.split("_", 1)
            if len(parts) == 2:
                tool_name = parts[0]
                method_name = parts[1]
            else:
                tool_name = func_name
                method_name = func_name

            # 查找并执行工具方法
            result = {"error": f"未找到工具: {func_name}"}

            for name, tool in self.tools.items():
                if hasattr(tool, func_name):
                    try:
                        method = getattr(tool, func_name)
                        result = method(**arguments)
                    except Exception as e:
                        result = {"error": str(e)}
                    break

            results.append(result)

        return results

    def reset(self):
        """重置对话历史"""
        self._init_system_message()

    def get_welcome_message(self) -> str:
        """获取欢迎消息"""
        return WELCOME_MESSAGE
