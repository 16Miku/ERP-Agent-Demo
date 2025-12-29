# 五矿集团 ERP Agent Demo

基于大语言模型的智能ERP助手，通过自然语言交互简化ERP系统操作。

## 项目概述

本项目为五矿集团开发的ERP智能助手Demo，旨在通过AI技术降低ERP系统使用门槛，提升业务处理效率。

### 核心功能

- **智能查询**：库存查询、订单查询、供应商查询
- **数据分析**：采购趋势、成本分析、库存预警
- **流程操作**：创建采购申请、查看审批状态
- **知识问答**：ERP系统使用指导

## 技术架构

```
┌─────────────────────────────────────────┐
│              前端 (Vue 3)                │
│     Element Plus + Pinia + Axios        │
└────────────────────┬────────────────────┘
                     │ HTTP/REST API
┌────────────────────▼────────────────────┐
│              后端 (FastAPI)              │
│   ┌─────────────────────────────────┐   │
│   │         ERP Agent               │   │
│   │  ┌─────────┐  ┌─────────────┐  │   │
│   │  │ LLM API │  │   Tools     │  │   │
│   │  └─────────┘  └─────────────┘  │   │
│   └─────────────────────────────────┘   │
└────────────────────┬────────────────────┘
                     │
┌────────────────────▼────────────────────┐
│           数据库 (SQLite)                │
│    物料、供应商、订单、库存、审批        │
└─────────────────────────────────────────┘
```

## 快速开始

### 环境要求

- Python 3.9+
- Node.js 18+
- npm 或 yarn

### 1. 后端启动

```bash
# 进入后端目录
cd Backend

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env 文件，配置 LLM API

# 启动服务
cd app
python main.py
```

后端服务将在 http://localhost:8000 启动

### 2. 前端启动

```bash
# 进入前端目录
cd Frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

前端服务将在 http://localhost:5173 启动

## 配置说明

### LLM API配置

编辑 `Backend/.env` 文件：

```env
# OpenAI兼容API配置
OPENAI_API_KEY=your-api-key
OPENAI_API_BASE=https://your-custom-endpoint/v1
OPENAI_MODEL_NAME=gpt-4

# 可选参数
LLM_TEMPERATURE=0.7
LLM_MAX_TOKENS=2000
```

支持任何兼容OpenAI API格式的服务：
- OpenAI官方API
- Azure OpenAI
- 本地部署模型（如Ollama、vLLM）
- 第三方代理服务

## API接口

| 接口 | 方法 | 描述 |
|------|------|------|
| `/api/welcome` | GET | 获取欢迎消息 |
| `/api/chat` | POST | 发送消息 |
| `/api/history/{session_id}` | GET | 获取历史 |
| `/api/sessions` | GET | 会话列表 |
| `/api/health` | GET | 健康检查 |

### 示例请求

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "查询铜矿石的库存"}'
```

## 项目结构

```
ERP-Agent-Demo/
├── Backend/                 # 后端服务
│   ├── app/
│   │   ├── main.py         # FastAPI入口
│   │   ├── config.py       # 配置管理
│   │   ├── agent/          # Agent核心
│   │   ├── tools/          # ERP工具
│   │   ├── database/       # 数据库
│   │   └── api/            # API路由
│   ├── requirements.txt
│   └── .env.example
│
├── Frontend/                # 前端应用
│   ├── src/
│   │   ├── components/     # Vue组件
│   │   ├── views/          # 页面
│   │   ├── stores/         # 状态管理
│   │   └── api/            # API调用
│   ├── package.json
│   └── vite.config.js
│
└── Plan/                    # 项目计划
    └── Plan-V1.md
```

## 演示场景

### 库存查询
```
用户：查询铜矿石的库存
Agent：当前铜矿石库存情况：
       - 华东仓库：1,500吨
       - 华北仓库：2,300吨
       总计：3,800吨
       安全库存线：5,000吨
       ⚠️ 当前库存低于安全线
```

### 创建采购申请
```
用户：帮我创建一个采购申请，从云南铜业采购1000吨铜矿石
Agent：采购申请已创建：
       订单号：PO20241229001
       物料：铜矿石
       供应商：云南铜业
       数量：1,000吨
       金额：￥4,500,000
       状态：待审批
```

## 开发说明

### 添加新工具

1. 在 `Backend/app/tools/` 创建工具文件
2. 继承 `BaseTool` 基类
3. 实现 `get_functions_schema()` 方法
4. 在 `__init__.py` 注册工具

### 修改提示词

编辑 `Backend/app/agent/prompts.py` 中的 `SYSTEM_PROMPT`

## License

MIT License
