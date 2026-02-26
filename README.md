# FastAPI + LangGraph + MCP Agent

> ⚠️ **实验性项目** - 代码仅供参考，生产环境使用需谨慎

一个探索 FastAPI + LangGraph + MCP 组合搭建 AI Agent 的实验项目。

记录了从"看起来很简单"到"这都能报错？"的完整踩坑过程。

## 🎯 项目目的

探索以下技术组合的可行性：

- **FastAPI** - 高性能异步 Web 框架
- **LangGraph** - Agent 流程编排
- **MCP (Model Context Protocol)** - 标准化工具调用协议

## 📝 文章记录

详细踩坑记录见：
- [知乎文章：用 FastAPI + LangGraph + MCP 搭 AI Agent，我踩了哪些坑](https://zhuanlan.zhihu.com/p/xxx)

## 🚀 快速开始

### 安装依赖

```bash
pip install fastapi uvicorn langgraph mcp pydantic
```

### 运行示例

```bash
# 启动 MCP Server
python mcp_server.py

# 启动 FastAPI（另一个终端）
python main.py
```

### 测试 API

```bash
curl -X POST "http://localhost:8000/chat" \
  -H "Content-Type: application/json" \
  -d '{"question": "今天天气怎么样"}'
```

## 📁 项目结构

```
.
├── main.py              # FastAPI + LangGraph 主应用
├── mcp_server.py        # MCP Server 示例
├── mcp_client.py        # MCP Client 封装
├── agent_graph.py       # LangGraph 流程定义
├── utils.py             # 工具函数（序列化等）
├── requirements.txt     # 依赖列表
└── README.md           # 本文件
```

## ⚠️ 已知问题

1. **并发性能** - MCP STDIO 传输不支持并发，高并发场景下需要额外处理
2. **上下文传递** - LangGraph 节点函数获取 FastAPI 上下文较麻烦
3. **类型序列化** - MCP 返回的数据需要手动处理才能被 JSON 序列化
4. **资源管理** - MCP Client 的生命周期管理需要额外注意

## 📋 TODO

- [ ] 支持 SSE 传输替代 STDIO
- [ ] 添加完整的错误处理和重试机制
- [ ] 实现更优雅的上下文传递方案
- [ ] 添加单元测试
- [ ] 性能基准测试
- [ ] 支持更多 MCP Tool 类型

## 🛠️ 技术栈

- Python 3.11+
- FastAPI 0.115+
- LangGraph 0.2+
- MCP SDK 1.0+
- Uvicorn

## 📄 License

MIT License

## 🤝 贡献

欢迎提交 Issue 和 PR！

这是一个实验性项目，主要目的是探索和记录，不保证生产可用性。