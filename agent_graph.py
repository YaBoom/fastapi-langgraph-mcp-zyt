"""
LangGraph Agent 流程定义
定义 Agent 的状态和节点逻辑
"""

from langgraph.graph import StateGraph, END
from typing import TypedDict, Annotated, Any
import operator

from mcp_client import call_mcp_tool


class AgentState(TypedDict):
    """Agent 状态定义"""
    question: str                    # 用户问题
    answer: str                      # 最终答案
    steps: Annotated[list, operator.add]  # 执行步骤（用于调试）
    tool_calls: list                 # Tool 调用记录


async def analyze_node(state: AgentState) -> AgentState:
    """
    分析节点 - 理解用户意图
    这里简化处理，直接调用 search tool
    """
    question = state["question"]
    
    # 记录步骤
    steps = state.get("steps", []) + [{"step": "analyze", "input": question}]
    
    return {
        "question": question,
        "steps": steps
    }


async def search_node(state: AgentState) -> AgentState:
    """
    搜索节点 - 调用 MCP Search Tool
    """
    question = state["question"]
    
    try:
        # 调用 MCP Search Tool
        result = await call_mcp_tool("search", {"query": question})
        
        steps = state.get("steps", []) + [
            {"step": "search", "result": result}
        ]
        
        return {
            "question": question,
            "steps": steps,
            "tool_calls": state.get("tool_calls", []) + ["search"]
        }
        
    except Exception as e:
        steps = state.get("steps", []) + [
            {"step": "search", "error": str(e)}
        ]
        return {
            "question": question,
            "steps": steps,
            "answer": f"搜索失败: {str(e)}"
        }


async def generate_node(state: AgentState) -> AgentState:
    """
    生成节点 - 基于搜索结果生成答案
    这里简化处理，实际应该调用 LLM
    """
    steps = state.get("steps", [])
    
    # 从 steps 中提取搜索结果
    search_result = None
    for step in steps:
        if step.get("step") == "search" and "result" in step:
            search_result = step["result"]
            break
    
    if search_result:
        # 简化：直接返回搜索结果
        results = search_result.get("results", [])
        answer = "根据搜索结果：\n" + "\n".join([f"- {r}" for r in results])
    else:
        answer = "抱歉，没有找到相关信息。"
    
    new_steps = steps + [{"step": "generate", "answer": answer}]
    
    return {
        "question": state["question"],
        "answer": answer,
        "steps": new_steps
    }


def should_search(state: AgentState) -> str:
    """
    路由函数 - 决定是否需要搜索
    这里简化处理，总是搜索
    """
    return "search"


def create_agent_graph():
    """
    创建 Agent Graph
    
    流程: analyze -> search -> generate -> END
    """
    # 创建 Graph
    workflow = StateGraph(AgentState)
    
    # 添加节点
    workflow.add_node("analyze", analyze_node)
    workflow.add_node("search", search_node)
    workflow.add_node("generate", generate_node)
    
    # 设置入口
    workflow.set_entry_point("analyze")
    
    # 添加边
    workflow.add_edge("analyze", "search")
    workflow.add_edge("search", "generate")
    workflow.add_edge("generate", END)
    
    # 编译 Graph
    return workflow.compile()


if __name__ == "__main__":
    # 测试
    import asyncio
    
    async def test():
        graph = create_agent_graph()
        result = await graph.ainvoke({
            "question": "今天天气怎么样",
            "steps": [],
            "tool_calls": []
        })
        print("Result:", result)
    
    asyncio.run(test())