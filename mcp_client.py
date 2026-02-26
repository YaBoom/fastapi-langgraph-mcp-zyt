"""
MCP Client 封装
处理 MCP Client 的初始化和生命周期管理
"""

from mcp import ClientSession, StdioServerParameters
from contextlib import AsyncExitStack
import asyncio

# 全局变量存储 MCP Client
_mcp_client: ClientSession = None
_exit_stack: AsyncExitStack = None


async def get_mcp_client() -> ClientSession:
    """
    获取 MCP Client 实例（单例模式）
    
    注意：这里使用全局变量来避免重复初始化
    在 FastAPI 多 worker 环境下可能需要调整
    """
    global _mcp_client, _exit_stack
    
    if _mcp_client is None:
        _exit_stack = AsyncExitStack()
        
        # 配置 MCP Server 参数
        server_params = StdioServerParameters(
            command="python",
            args=["mcp_server.py"],
            env=None
        )
        
        # 建立连接
        stdio_transport = await _exit_stack.enter_async_context(
            stdio_client(server_params)
        )
        stdio, write = stdio_transport
        
        _mcp_client = await _exit_stack.enter_async_context(
            ClientSession(stdio, write)
        )
        
        # 初始化会话
        await _mcp_client.initialize()
    
    return _mcp_client


async def close_mcp_client():
    """关闭 MCP Client"""
    global _mcp_client, _exit_stack
    
    if _exit_stack:
        await _exit_stack.aclose()
        _mcp_client = None
        _exit_stack = None


async def call_mcp_tool(tool_name: str, arguments: dict) -> dict:
    """
    调用 MCP Tool
    
    Args:
        tool_name: Tool 名称
        arguments: Tool 参数
        
    Returns:
        Tool 执行结果（已序列化）
    """
    client = await get_mcp_client()
    
    try:
        result = await client.call_tool(tool_name, arguments)
        # 序列化结果
        return serialize_mcp_result(result)
    except Exception as e:
        return {"error": str(e), "tool": tool_name}


def serialize_mcp_result(result) -> dict:
    """
    序列化 MCP 返回结果
    处理 datetime、Pydantic 模型等非 JSON 原生类型
    """
    from datetime import datetime
    
    if isinstance(result, dict):
        return {k: serialize_mcp_result(v) for k, v in result.items()}
    elif isinstance(result, list):
        return [serialize_mcp_result(item) for item in result]
    elif isinstance(result, datetime):
        return result.isoformat()
    elif hasattr(result, 'model_dump'):  # Pydantic v2
        return result.model_dump()
    elif hasattr(result, 'dict'):  # Pydantic v1
        return result.dict()
    else:
        return result


# 导入需要延迟导入的函数
from mcp.client.stdio import stdio_client