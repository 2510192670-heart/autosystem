---
name: 长周期Agent Harness系统实现
overview: 基于Anthropic文章《Effective Harnesses for Long-Running Agents》，构建一套完整的双Agent（Initializer + Coding）长周期开发系统，包含Agent框架、进度管理、功能列表追踪等核心组件。
todos:
  - id: project-structure
    content: 创建项目目录结构和基础配置文件(pyproject.toml, requirements.txt)
    status: completed
  - id: tool-base
    content: 实现工具基类和核心工具(think, file_tools)
    status: completed
    dependencies:
      - project-structure
  - id: history-util
    content: 实现消息历史管理器(history_util.py)
    status: completed
    dependencies:
      - project-structure
  - id: mcp-connections
    content: 实现MCP连接管理(connections.py, mcp_tool.py)
    status: completed
    dependencies:
      - project-structure
  - id: core-agent
    content: 实现Agent核心类(agent.py)
    status: completed
    dependencies:
      - tool-base
      - history-util
      - mcp-connections
  - id: progress-system
    content: 实现进度管理系统(feature_manager, progress_tracker)
    status: completed
    dependencies:
      - project-structure
  - id: entry-scripts
    content: 创建初始化脚本和Agent入口点(init.sh, run_initializer.py, run_coding_agent.py)
    status: completed
    dependencies:
      - core-agent
      - progress-system
  - id: skill-creation
    content: 使用[skill:skill-creator]创建长周期Agent专用skill
    status: completed
    dependencies:
      - entry-scripts
---

## 产品概述

基于Anthropic工程博客《Effective Harnesses for Long-Running Agents》，构建一套长周期Agent系统，解决Agent上下文窗口重启后无记忆的问题，实现类似"轮班工程师"的持续开发工作流。

## 核心功能

- **双Agent架构**：Initializer Agent负责首次会话搭建骨架和功能列表，Coding Agent负责后续会话增量开发
- **进度持久化**：通过feature_list.json和claude-progress.txt实现跨会话记忆
- **增量开发工作流**：每次会话只实现一个功能，完成后更新进度并提交
- **工具系统**：文件操作、代码执行、MCP连接、网络搜索等工具支持
- **历史管理**：支持token追踪、上下文截断、缓存优化

## 技术栈选择

- **语言**: Python 3.10+
- **AI SDK**: Anthropic Python SDK (anthropic)
- **配置管理**: JSON配置文件
- **进程通信**: MCP协议 (STDIO/SSE)
- **进度追踪**: 文本文件 + JSON结构化数据

## 实现方案

采用分层架构设计，核心组件包括：

### 系统架构

```
┌─────────────────────────────────────────────────────────┐
│                    Entry Points                         │
│  ┌─────────────────┐    ┌─────────────────────────────┐ │
│  │  init.sh        │    │  run_coding_agent.py       │ │
│  │  (Initializer)  │    │  (Coding Agent)            │ │
│  └────────┬────────┘    └─────────────┬───────────────┘ │
└───────────┼───────────────────────────┼─────────────────┘
            │                           │
┌───────────▼───────────────────────────▼─────────────────┐
│                   Core Agent Layer                      │
│  ┌─────────────────────────────────────────────────────┐│
│  │  Agent (agent.py)                                   ││
│  │  - 消息循环管理  - 工具调用  - MCP连接  - 历史管理   ││
│  └─────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────┘
            │
┌───────────▼─────────────────────────────────────────────┐
│                   Tools Layer                           │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌───────────┐  │
│  │ Think    │ │ File     │ │ Code     │ │ Web       │  │
│  │ Tool     │ │ Tools    │ │ Execution│ │ Search    │  │
│  └──────────┘ └──────────┘ └──────────┘ └───────────┘  │
└─────────────────────────────────────────────────────────┘
            │
┌───────────▼─────────────────────────────────────────────┐
│                   Utilities Layer                       │
│  ┌──────────────┐ ┌──────────────┐ ┌────────────────┐  │
│  │ History      │ │ Tool         │ │ MCP            │  │
│  │ Manager      │ │ Executor     │ │ Connections    │  │
│  └──────────────┘ └──────────────┘ └────────────────┘  │
└─────────────────────────────────────────────────────────┘
```

### 数据流设计

1. **Initializer Agent工作流**：启动 → 分析项目需求 → 创建feature_list.json → 搭建项目骨架 → 写入claude-progress.txt
2. **Coding Agent工作流**：启动 → 读取claude-progress.txt → 解析feature_list.json → 选择下一个未完成功能 → 实现并测试 → 提交代码 → 更新进度

### 目录结构

```
d:/CCAUTOK/
├── src/
│   ├── __init__.py                    # [NEW] 包初始化
│   ├── agent.py                       # [NEW] Agent核心类，消息循环、工具调用、MCP管理
│   ├── tools/
│   │   ├── __init__.py                # [NEW] 工具模块初始化
│   │   ├── base.py                    # [NEW] 工具基类，定义Tool接口
│   │   ├── think.py                   # [NEW] 思考工具，用于Agent推理
│   │   ├── file_tools.py              # [NEW] 文件读写工具
│   │   ├── code_execution.py          # [NEW] 代码执行工具
│   │   ├── web_search.py              # [NEW] 网络搜索工具
│   │   └── mcp_tool.py                # [NEW] MCP工具包装器
│   ├── utils/
│   │   ├── __init__.py                # [NEW] 工具模块初始化
│   │   ├── history_util.py            # [NEW] 消息历史管理，token追踪截断
│   │   ├── tool_util.py               # [NEW] 工具执行器，支持并行
│   │   └── connections.py             # [NEW] MCP连接管理(STDIO/SSE)
│   └── progress/
│       ├── __init__.py                # [NEW] 进度模块初始化
│       ├── feature_manager.py         # [NEW] 功能列表管理器
│       └── progress_tracker.py        # [NEW] 进度追踪器
├── config/
│   ├── agent_config.json              # [NEW] Agent配置文件
│   └── tools_config.json              # [NEW] 工具配置
├── templates/
│   └── feature_list_template.json     # [NEW] 功能列表模板
├── scripts/
│   ├── init.sh                        # [NEW] 初始化脚本
│   ├── run_initializer.py             # [NEW] Initializer Agent入口
│   └── run_coding_agent.py            # [NEW] Coding Agent入口
├── logs/
│   └── .gitkeep                       # [NEW] 日志目录
├── pyproject.toml                     # [NEW] 项目依赖配置
├── requirements.txt                   # [NEW] Python依赖列表
└── README.md                          # [NEW] 项目文档
```

## 实现要点

- **历史管理**：实现token计数、上下文截断策略、消息缓存优化
- **工具系统**：采用注册模式，支持工具热加载和MCP扩展
- **进度持久化**：使用JSON格式存储功能列表，文本格式记录详细进度日志
- **错误处理**：实现重试机制、超时控制、优雅降级
- **性能优化**：工具并行执行、消息流式处理、缓存策略

## Agent Extensions

### SubAgent

- **code-explorer**
- Purpose: 探索Anthropic官方claude-quickstarts仓库的agent实现模式，获取最佳实践参考
- Expected outcome: 确认工具接口设计、消息格式、MCP连接方式等技术细节

### Skill

- **skill-creator**
- Purpose: 创建长周期Agent系统的专用skill，封装初始化和运行工作流
- Expected outcome: 生成可复用的skill配置，简化后续项目初始化