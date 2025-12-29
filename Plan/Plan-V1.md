# 五矿集团 ERP Agent 开发计划 V1

## 1. 项目概述

### 1.1 项目背景
中国五矿集团是国务院国资委直接监管的中央企业，业务涵盖金属矿产、冶金建设、贸易物流、金融地产等多个领域。传统ERP系统操作复杂，员工需要经过大量培训才能熟练使用。通过开发ERP Agent，可以让员工通过自然语言与系统交互，大幅提升工作效率。

### 1.2 项目目标
- 构建一个智能化的ERP Agent Demo
- 实现自然语言驱动的ERP操作
- 降低ERP系统使用门槛
- 提升业务处理效率

### 1.3 核心价值
| 痛点 | 解决方案 |
|------|----------|
| ERP操作复杂，学习成本高 | 自然语言交互，零学习成本 |
| 跨系统查询效率低 | Agent统一入口，一句话完成 |
| 报表生成耗时长 | 智能生成，实时分析 |
| 审批流程繁琐 | 智能提醒，一键处理 |

---

## 2. 技术架构

### 2.1 整体架构图

```
┌─────────────────────────────────────────────────────────────────┐
│                        用户交互层                                │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐              │
│  │   Web UI    │  │  企业微信    │  │   钉钉      │              │
│  └─────────────┘  └─────────────┘  └─────────────┘              │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                      ERP Agent 核心层                            │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │                    Agent 控制器                          │    │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐              │    │
│  │  │ 意图识别  │  │ 任务规划  │  │ 执行引擎  │              │    │
│  │  └──────────┘  └──────────┘  └──────────┘              │    │
│  └─────────────────────────────────────────────────────────┘    │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │                     工具层 (Tools)                       │    │
│  │  ┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐           │    │
│  │  │采购工具 │ │库存工具 │ │财务工具 │ │报表工具 │           │    │
│  │  └────────┘ └────────┘ └────────┘ └────────┘           │    │
│  └─────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                        数据层                                    │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐              │
│  │  ERP数据库   │  │  知识库     │  │  日志存储   │              │
│  │  (模拟)     │  │ (向量DB)    │  │             │              │
│  └─────────────┘  └─────────────┘  └─────────────┘              │
└─────────────────────────────────────────────────────────────────┘
```

### 2.2 技术选型

| 组件 | 技术方案 | 选择理由 |
|------|----------|----------|
| LLM | OpenAI兼容API（自定义endpoint） | 灵活接入各类模型，支持私有部署 |
| Agent框架 | LangChain / 自研 | 成熟的工具调用机制 |
| 后端 | Python FastAPI | 快速开发，异步支持 |
| 前端 | Vue 3 + Vite | 现代化前端框架，开发体验好 |
| 向量数据库 | ChromaDB | 轻量级，易于部署 |
| 模拟ERP数据 | SQLite | 简单，无需额外部署 |

### 2.3 LLM接入配置

采用OpenAI兼容API方式，支持自定义endpoint，可灵活接入：
- 私有部署的大模型（如本地LLaMA、Qwen等）
- 第三方API代理服务
- 企业内部模型服务

**配置示例（.env文件）：**
```bash
# OpenAI兼容API配置
OPENAI_API_KEY=your-api-key
OPENAI_API_BASE=https://your-custom-endpoint.com/v1
OPENAI_MODEL_NAME=gpt-4  # 或其他兼容模型名称
```

**代码调用示例：**
```python
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_API_BASE")
)

response = client.chat.completions.create(
    model=os.getenv("OPENAI_MODEL_NAME"),
    messages=[{"role": "user", "content": "你好"}]
)
```

**LangChain集成：**
```python
from langchain_openai import ChatOpenAI

llm = ChatOpenAI(
    model=os.getenv("OPENAI_MODEL_NAME"),
    openai_api_key=os.getenv("OPENAI_API_KEY"),
    openai_api_base=os.getenv("OPENAI_API_BASE"),
    temperature=0.7
)
```

---

## 3. 功能模块设计

### 3.1 Demo阶段核心功能

#### 模块一：智能查询
- 库存查询：「查一下铜矿石的当前库存」
- 订单查询：「上个月华东区域的订单汇总」
- 供应商查询：「列出评级A级的供应商」

#### 模块二：数据分析
- 销售分析：「分析今年各产品线的销售趋势」
- 成本分析：「对比各矿区的开采成本」
- 库存预警：「哪些物料库存低于安全线」

#### 模块三：流程操作
- 采购申请：「帮我创建一个铜矿石采购申请，数量500吨」
- 审批处理：「查看待我审批的单据」
- 报表生成：「生成本月采购汇总报表」

#### 模块四：知识问答
- 制度查询：「采购超过100万需要什么审批流程」
- 操作指导：「如何在系统中做库存调拨」

### 3.2 用户交互流程

```
用户输入
    │
    ▼
┌──────────────┐
│   意图识别    │ ──→ 判断用户想做什么
└──────────────┘
    │
    ▼
┌──────────────┐
│   参数提取    │ ──→ 提取关键业务参数
└──────────────┘
    │
    ▼
┌──────────────┐
│   任务规划    │ ──→ 规划执行步骤
└──────────────┘
    │
    ▼
┌──────────────┐
│   工具调用    │ ──→ 调用对应ERP功能
└──────────────┘
    │
    ▼
┌──────────────┐
│   结果整合    │ ──→ 整理返回结果
└──────────────┘
    │
    ▼
自然语言回复
```

---

## 4. 数据模型设计

### 4.1 模拟ERP数据库表结构

```sql
-- 物料主数据
CREATE TABLE materials (
    material_id VARCHAR(20) PRIMARY KEY,
    name VARCHAR(100),
    category VARCHAR(50),
    unit VARCHAR(10),
    safety_stock DECIMAL(10,2),
    current_stock DECIMAL(10,2)
);

-- 供应商主数据
CREATE TABLE suppliers (
    supplier_id VARCHAR(20) PRIMARY KEY,
    name VARCHAR(100),
    rating CHAR(1),
    contact VARCHAR(50),
    region VARCHAR(50)
);

-- 采购订单
CREATE TABLE purchase_orders (
    po_id VARCHAR(20) PRIMARY KEY,
    supplier_id VARCHAR(20),
    material_id VARCHAR(20),
    quantity DECIMAL(10,2),
    unit_price DECIMAL(10,2),
    status VARCHAR(20),
    created_at DATETIME,
    created_by VARCHAR(50)
);

-- 库存记录
CREATE TABLE inventory (
    id INTEGER PRIMARY KEY,
    material_id VARCHAR(20),
    warehouse VARCHAR(50),
    quantity DECIMAL(10,2),
    updated_at DATETIME
);

-- 审批流程
CREATE TABLE approvals (
    approval_id VARCHAR(20) PRIMARY KEY,
    document_type VARCHAR(20),
    document_id VARCHAR(20),
    status VARCHAR(20),
    approver VARCHAR(50),
    created_at DATETIME
);
```

### 4.2 示例数据

将预置五矿业务相关的模拟数据：
- 矿产类物料（铜矿石、铁矿石、锌矿等）
- 典型供应商（矿业公司、物流公司等）
- 历史订单数据
- 库存数据

---

## 5. 开发计划

### 5.1 开发阶段

| 阶段 | 内容 | 时间 | 交付物 |
|------|------|------|--------|
| Phase 1 | 基础框架搭建 | 3天 | 项目骨架、数据库、基础Agent |
| Phase 2 | 核心功能开发 | 5天 | 查询、分析、流程处理功能 |
| Phase 3 | UI界面开发 | 2天 | Web交互界面 |
| Phase 4 | 测试优化 | 2天 | 完整Demo |

### 5.2 详细任务分解

#### Phase 1：基础框架搭建（3天）

**Day 1：项目初始化**
- [ ] 创建项目结构
- [ ] 配置开发环境
- [ ] 设计数据库Schema
- [ ] 创建SQLite数据库并导入示例数据

**Day 2：Agent框架搭建**
- [ ] 实现基础Agent类
- [ ] 配置LLM接口
- [ ] 实现工具注册机制
- [ ] 编写基础提示词

**Day 3：工具层开发**
- [ ] 实现数据库查询工具
- [ ] 实现库存查询工具
- [ ] 实现订单查询工具
- [ ] 单元测试

#### Phase 2：核心功能开发（5天）

**Day 4-5：查询功能**
- [ ] 库存查询完善
- [ ] 订单查询完善
- [ ] 供应商查询
- [ ] 多条件组合查询

**Day 6-7：分析功能**
- [ ] 销售数据分析
- [ ] 库存预警分析
- [ ] 趋势图表生成

**Day 8：流程操作**
- [ ] 采购申请创建
- [ ] 审批流程模拟
- [ ] 状态更新操作

#### Phase 3：前端界面开发（2天）

**Day 9：前端搭建**
- [ ] Vue 3项目初始化（Vite）
- [ ] 配置路由和状态管理
- [ ] 实现对话窗口组件
- [ ] 实现消息展示组件

**Day 10：前端完善**
- [ ] 对接后端API
- [ ] 实现数据图表展示
- [ ] 历史记录功能
- [ ] 样式美化与响应式

#### Phase 4：测试优化（2天）

**Day 11：功能测试**
- [ ] 端到端测试
- [ ] 异常处理优化
- [ ] 性能优化

**Day 12：演示准备**
- [ ] 演示脚本编写
- [ ] 文档完善
- [ ] Demo视频录制

---

## 6. 项目结构

采用前后端分离架构：

```
ERP-Agent-Demo/
├── Plan/
│   └── Plan-V1.md                  # 项目计划
│
├── Backend/                         # 后端服务
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                 # FastAPI主程序入口
│   │   ├── config.py               # 配置管理
│   │   ├── agent/
│   │   │   ├── __init__.py
│   │   │   ├── erp_agent.py        # Agent核心类
│   │   │   ├── prompts.py          # 提示词模板
│   │   │   └── llm_client.py       # LLM客户端封装
│   │   ├── tools/
│   │   │   ├── __init__.py
│   │   │   ├── base.py             # 工具基类
│   │   │   ├── inventory.py        # 库存工具
│   │   │   ├── order.py            # 订单工具
│   │   │   ├── supplier.py         # 供应商工具
│   │   │   ├── analysis.py         # 分析工具
│   │   │   └── workflow.py         # 流程工具
│   │   ├── database/
│   │   │   ├── __init__.py
│   │   │   ├── db.py               # 数据库连接
│   │   │   ├── models.py           # SQLAlchemy模型
│   │   │   └── init_data.py        # 初始化示例数据
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── routes.py           # API路由
│   │   │   └── schemas.py          # Pydantic模型
│   │   └── utils/
│   │       ├── __init__.py
│   │       └── helpers.py          # 辅助函数
│   ├── data/
│   │   └── erp.db                  # SQLite数据库
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── test_agent.py           # Agent测试
│   │   └── test_api.py             # API测试
│   ├── requirements.txt            # Python依赖
│   ├── .env.example                # 环境变量示例
│   └── README.md                   # 后端说明
│
├── Frontend/                        # 前端应用
│   ├── src/
│   │   ├── components/
│   │   │   ├── ChatWindow.vue      # 对话窗口组件
│   │   │   ├── MessageItem.vue     # 消息项组件
│   │   │   ├── InputBox.vue        # 输入框组件
│   │   │   ├── Sidebar.vue         # 侧边栏组件
│   │   │   └── DataChart.vue       # 数据图表组件
│   │   ├── views/
│   │   │   ├── Home.vue            # 主页面
│   │   │   └── History.vue         # 历史记录页
│   │   ├── stores/
│   │   │   └── chat.js             # 聊天状态管理
│   │   ├── api/
│   │   │   └── agent.js            # API调用封装
│   │   ├── assets/
│   │   │   └── styles/             # 样式文件
│   │   ├── App.vue                 # 根组件
│   │   └── main.js                 # 入口文件
│   ├── public/
│   │   └── index.html
│   ├── package.json                # 前端依赖
│   ├── vite.config.js              # Vite配置
│   └── README.md                   # 前端说明
│
├── docker-compose.yml              # Docker编排（可选）
└── README.md                       # 项目总说明
```

### 6.1 后端技术栈
- **框架**: FastAPI
- **数据库ORM**: SQLAlchemy
- **数据验证**: Pydantic
- **LLM调用**: OpenAI SDK (兼容模式)
- **Agent框架**: LangChain

### 6.2 前端技术栈
- **框架**: Vue 3
- **构建工具**: Vite
- **状态管理**: Pinia
- **UI组件**: Element Plus / Naive UI
- **图表**: ECharts
- **HTTP客户端**: Axios

### 6.3 前后端交互

**API接口设计：**

| 接口 | 方法 | 描述 |
|------|------|------|
| `/api/chat` | POST | 发送消息，获取Agent响应 |
| `/api/chat/stream` | POST | 流式响应（SSE） |
| `/api/history` | GET | 获取对话历史 |
| `/api/history/{id}` | DELETE | 删除指定对话 |

**请求示例：**
```json
POST /api/chat
{
  "message": "查询铜矿石的库存",
  "session_id": "uuid-xxx"
}
```

**响应示例：**
```json
{
  "reply": "当前铜矿石库存情况如下...",
  "data": {
    "type": "inventory",
    "items": [...]
  },
  "tools_used": ["inventory_query"]
}
```

---

## 7. 演示场景

### 场景1：库存查询
```
用户：现在铜矿石库存有多少？
Agent：根据系统数据，当前铜矿石库存情况如下：
       - 华东仓库：1,500吨
       - 华北仓库：2,300吨
       - 西南仓库：800吨
       总计：4,600吨
       安全库存线：5,000吨
       ⚠️ 提醒：当前库存低于安全线，建议及时补货。
```

### 场景2：采购申请
```
用户：帮我创建一个铜矿石采购申请，从云南铜业采购1000吨
Agent：好的，我来帮您创建采购申请：
       📋 采购申请单
       ─────────────────
       物料：铜矿石
       供应商：云南铜业有限公司
       数量：1,000吨
       参考单价：￥4,500/吨
       预计金额：￥4,500,000

       请确认是否提交？(是/否)
```

### 场景3：数据分析
```
用户：分析一下上个季度各矿区的采购成本对比
Agent：上季度各矿区采购成本分析：

       [柱状图展示]

       分析结论：
       1. 华东矿区成本最高，达2,300万元
       2. 西南矿区成本效率最优，单位成本低于平均值15%
       3. 建议优化华东矿区供应商结构
```

---

## 8. 风险与应对

| 风险 | 可能性 | 影响 | 应对措施 |
|------|--------|------|----------|
| LLM理解偏差 | 中 | 高 | 增加示例、优化提示词 |
| 复杂查询失败 | 中 | 中 | 分步执行、用户确认 |
| API调用延迟 | 低 | 中 | 增加缓存、异步处理 |
| 数据安全顾虑 | 高 | 高 | Demo使用模拟数据 |

---

## 9. 后续扩展

### 9.1 短期扩展（Demo后）
- 接入真实ERP系统API
- 增加更多业务模块
- 支持多轮复杂对话

### 9.2 中期扩展
- 集成企业微信/钉钉
- 增加语音交互
- 支持移动端

### 9.3 长期规划
- 多Agent协作
- 自主学习优化
- 与其他系统集成（OA、HR等）

---

## 10. 附录

### 10.1 参考资源
- LangChain官方文档
- OpenAI API文档（兼容接口规范）
- Streamlit组件库

### 10.2 团队分工建议
- 后端开发：Agent核心、工具开发
- 前端开发：UI界面
- 业务专家：场景设计、数据准备

---

*文档版本：V1.2*
*创建日期：2025-12-29*
*更新日期：2025-12-29*
*更新历史：*
- *V1.1: LLM调用方式改为OpenAI兼容API（自定义endpoint）*
- *V1.2: 项目结构改为Frontend/Backend前后端分离架构*
