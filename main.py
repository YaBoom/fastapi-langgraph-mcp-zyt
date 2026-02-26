from fastapi import FastAPI, HTTPException
from contextlib import asynccontextmanager
from pydantic import BaseModel
import asyncio

from agent_graph import create_agent_graph
from mcp_client import get_mcp_client, close_mcp_client


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时初始化 MCP Client
    print("🚀 正在初始化 MCP Client...")
    await get_mcp_client()
    print("✅ MCP Client 初始化完成")
    
    yield
    
    # 关闭时清理
    print("🛑 正在关闭 MCP Client...")
    await close_mcp_client()
    print("✅ MCP Client 已关闭")


app = FastAPI(
    title="FastAPI LangGraph MCP Agent",
    description="FastAPI + LangGraph + MCP 实验项目",
    version="0.1.0",
    lifespan=lifespan
)


class ChatRequest(BaseModel):
    question: str


class ChatResponse(BaseModel):
    answer: str
    steps: list = []


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    聊天接口 - 使用 LangGraph + MCP 处理用户问题
    """
    try:
        # 创建 Agent Graph
        graph = create_agent_graph()
        
        # 运行 Graph
        result = await graph.ainvoke({
            "question": request.question,
            "steps": []
        })
        
        return ChatResponse(
            answer=result.get("answer", "抱歉，我无法回答这个问题"),
            steps=result.get("steps", [])
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"处理失败: {str(e)}")


@app.get("/health")
async def health_check():
    """健康检查接口"""
    return {"status": "healthy", "service": "fastapi-langgraph-mcp-agent"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)