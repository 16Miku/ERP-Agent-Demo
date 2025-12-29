"""
辅助函数
"""
from typing import Union


def format_currency(amount: Union[int, float], symbol: str = "￥") -> str:
    """
    格式化货币金额

    Args:
        amount: 金额
        symbol: 货币符号

    Returns:
        格式化后的字符串
    """
    if amount >= 100000000:
        return f"{symbol}{amount / 100000000:.2f}亿"
    elif amount >= 10000:
        return f"{symbol}{amount / 10000:.2f}万"
    else:
        return f"{symbol}{amount:,.2f}"


def format_quantity(quantity: Union[int, float], unit: str = "吨") -> str:
    """
    格式化数量

    Args:
        quantity: 数量
        unit: 单位

    Returns:
        格式化后的字符串
    """
    if quantity >= 10000:
        return f"{quantity / 10000:.2f}万{unit}"
    else:
        return f"{quantity:,.2f}{unit}"


def truncate_string(s: str, max_length: int = 50) -> str:
    """
    截断字符串

    Args:
        s: 原字符串
        max_length: 最大长度

    Returns:
        截断后的字符串
    """
    if len(s) <= max_length:
        return s
    return s[:max_length - 3] + "..."
