"""
LLM客户端封装
支持OpenAI兼容API（自定义endpoint）
"""
import os
from typing import List, Dict, Any, Optional, AsyncGenerator
from openai import OpenAI, AsyncOpenAI
import json

from app.config import settings


class LLMClient:
    """LLM客户端封装类"""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        model: Optional[str] = None
    ):
        """
        初始化LLM客户端

        Args:
            api_key: API密钥，默认从环境变量读取
            base_url: API基础URL，默认从环境变量读取
            model: 模型名称，默认从环境变量读取
        """
        self.api_key = api_key or settings.OPENAI_API_KEY
        self.base_url = base_url or settings.OPENAI_API_BASE
        self.model = model or settings.OPENAI_MODEL_NAME

        # 同步客户端
        self.client = OpenAI(
            api_key=self.api_key,
            base_url=self.base_url
        )

        # 异步客户端
        self.async_client = AsyncOpenAI(
            api_key=self.api_key,
            base_url=self.base_url
        )

    def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: float = None,
        max_tokens: int = None,
        tools: List[Dict] = None,
        tool_choice: str = "auto"
    ) -> Dict[str, Any]:
        """
        同步聊天完成

        Args:
            messages: 消息列表
            temperature: 温度参数
            max_tokens: 最大token数
            tools: 工具定义列表
            tool_choice: 工具选择策略

        Returns:
            完成结果字典
        """
        params = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature or settings.LLM_TEMPERATURE,
            "max_tokens": max_tokens or settings.LLM_MAX_TOKENS,
        }

        if tools:
            params["tools"] = tools
            params["tool_choice"] = tool_choice

        response = self.client.chat.completions.create(**params)

        return self._parse_response(response)

    async def async_chat(
        self,
        messages: List[Dict[str, str]],
        temperature: float = None,
        max_tokens: int = None,
        tools: List[Dict] = None,
        tool_choice: str = "auto"
    ) -> Dict[str, Any]:
        """
        异步聊天完成

        Args:
            messages: 消息列表
            temperature: 温度参数
            max_tokens: 最大token数
            tools: 工具定义列表
            tool_choice: 工具选择策略

        Returns:
            完成结果字典
        """
        params = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature or settings.LLM_TEMPERATURE,
            "max_tokens": max_tokens or settings.LLM_MAX_TOKENS,
        }

        if tools:
            params["tools"] = tools
            params["tool_choice"] = tool_choice

        response = await self.async_client.chat.completions.create(**params)

        return self._parse_response(response)

    async def async_chat_stream(
        self,
        messages: List[Dict[str, str]],
        temperature: float = None,
        max_tokens: int = None,
    ) -> AsyncGenerator[str, None]:
        """
        异步流式聊天

        Args:
            messages: 消息列表
            temperature: 温度参数
            max_tokens: 最大token数

        Yields:
            流式文本块
        """
        params = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature or settings.LLM_TEMPERATURE,
            "max_tokens": max_tokens or settings.LLM_MAX_TOKENS,
            "stream": True
        }

        stream = await self.async_client.chat.completions.create(**params)

        async for chunk in stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content

    def _parse_response(self, response) -> Dict[str, Any]:
        """解析API响应"""
        choice = response.choices[0]
        message = choice.message

        result = {
            "content": message.content,
            "role": message.role,
            "finish_reason": choice.finish_reason,
            "tool_calls": None
        }

        # 解析工具调用
        if message.tool_calls:
            result["tool_calls"] = [
                {
                    "id": tc.id,
                    "type": tc.type,
                    "function": {
                        "name": tc.function.name,
                        "arguments": json.loads(tc.function.arguments)
                    }
                }
                for tc in message.tool_calls
            ]

        return result


# 全局客户端实例
llm_client = LLMClient()
