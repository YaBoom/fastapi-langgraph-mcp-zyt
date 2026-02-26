"""
MCP Server 示例
提供一个简单的 MCP Server，模拟搜索和天气查询功能
"""

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import TextContent, Tool
import json


# 创建 MCP Server
app = Server("demo-server")


@app.list_tools()
async def list_tools() -> list[Tool]:
    """列出可用的 Tools"""
    return [
        Tool(
            name="search",
            description="搜索信息",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "搜索关键词"
                    }
                },
                "required": ["query"]
            }
        ),
        Tool(
            name="get_weather",
            description="获取天气信息",
            inputSchema={
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "城市名称"
                    }
                },
                "required": ["city"]
            }
        ),
        Tool(
            name="calculate",
            description="计算表达式",
            inputSchema={
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "数学表达式，如 1 + 2 * 3"
                    }
                },
                "required": ["expression"]
            }
        )
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list:
    """处理 Tool 调用"""
    
    if name == "search":
        query = arguments.get("query", "")
        # 模拟搜索结果
        result = {
            "query": query,
            "results": [
                f"关于 '{query}' 的搜索结果 1",
                f"关于 '{query}' 的搜索结果 2",
                f"关于 '{query}' 的搜索结果 3"
            ],
            "total": 3
        }
        return [TextContent(type="text", text=json.dumps(result, ensure_ascii=False))]
    
    elif name == "get_weather":
        city = arguments.get("city", "")
        # 模拟天气查询
        import random
        weather_types = ["晴天", "多云", "阴天", "小雨"]
        result = {
            "city": city,
            "weather": random.choice(weather_types),
            "temperature": random.randint(15, 30),
            "humidity": random.randint(40, 80)
        }
        return [TextContent(type="text", text=json.dumps(result, ensure_ascii=False))]
    
    elif name == "calculate":
        expression = arguments.get("expression", "")
        try:
            # 注意：实际生产环境不要使用 eval，这里仅作演示
            result = eval(expression)
            return [TextContent(type="text", text=str(result))]
        except Exception as e:
            return [TextContent(type="text", text=f"计算错误: {str(e)}")]
    
    else:
        return [TextContent(type="text", text=f"未知工具: {name}")]


async def main():
    """运行 MCP Server"""
    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())