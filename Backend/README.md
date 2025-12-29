# 五矿ERP Agent 后端服务

基于FastAPI + LangChain构建的智能ERP助手后端。

## 快速开始

### 1. 安装依赖

```bash
cd Backend
pip install -r requirements.txt
```

### 2. 配置环境变量

复制`.env.example`为`.env`并修改配置：

```bash
cp .env.example .env
```

编辑`.env`文件，配置LLM API：

```env
OPENAI_API_KEY=your-api-key
OPENAI_API_BASE=https://your-custom-endpoint/v1
OPENAI_MODEL_NAME=gpt-4
```

### 3. 启动服务

```bash
cd app
python main.py
```

或使用uvicorn：

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 4. 访问API文档

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## API接口

| 接口 | 方法 | 描述 |
|------|------|------|
| `/api/welcome` | GET | 获取欢迎消息 |
| `/api/chat` | POST | 与Agent对话 |
| `/api/history/{session_id}` | GET | 获取对话历史 |
| `/api/history/{session_id}` | DELETE | 删除对话历史 |
| `/api/sessions` | GET | 获取会话列表 |
| `/api/reset/{session_id}` | POST | 重置会话 |
| `/api/health` | GET | 健康检查 |

## 项目结构

```
Backend/
├── app/
│   ├── main.py           # FastAPI主入口
│   ├── config.py         # 配置管理
│   ├── agent/            # Agent核心
│   │   ├── erp_agent.py  # Agent类
│   │   ├── llm_client.py # LLM客户端
│   │   └── prompts.py    # 提示词模板
│   ├── tools/            # 工具层
│   │   ├── inventory.py  # 库存工具
│   │   ├── order.py      # 订单工具
│   │   ├── supplier.py   # 供应商工具
│   │   └── analysis.py   # 分析工具
│   ├── database/         # 数据库
│   │   ├── db.py         # 连接配置
│   │   ├── models.py     # 数据模型
│   │   └── init_data.py  # 初始化数据
│   └── api/              # API层
│       ├── routes.py     # 路由定义
│       └── schemas.py    # 数据模式
├── data/                 # 数据目录
├── tests/                # 测试目录
├── requirements.txt      # 依赖配置
└── .env.example          # 环境变量示例
```

## 功能模块

### 库存管理
- 查询库存
- 库存预警
- 库存分析

### 订单管理
- 查询订单
- 创建订单
- 订单统计

### 供应商管理
- 供应商查询
- 供应商排名
- 供应商详情

### 数据分析
- 采购趋势分析
- 成本分析
- 报表生成
