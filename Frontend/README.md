# 五矿ERP Agent 前端

基于Vue 3 + Element Plus构建的智能ERP助手前端界面。

## 快速开始

### 1. 安装依赖

```bash
cd Frontend
npm install
```

### 2. 启动开发服务器

```bash
npm run dev
```

访问 http://localhost:5173

### 3. 构建生产版本

```bash
npm run build
```

## 技术栈

- **Vue 3** - 渐进式JavaScript框架
- **Vite** - 下一代前端构建工具
- **Pinia** - Vue状态管理
- **Element Plus** - Vue 3组件库
- **Axios** - HTTP客户端
- **Marked** - Markdown渲染

## 项目结构

```
Frontend/
├── src/
│   ├── api/              # API调用
│   │   └── agent.js      # Agent API封装
│   ├── assets/           # 静态资源
│   │   └── styles/       # 样式文件
│   ├── components/       # 组件
│   │   ├── ChatWindow.vue   # 聊天窗口
│   │   ├── InputBox.vue     # 输入框
│   │   └── DataCard.vue     # 数据卡片
│   ├── stores/           # Pinia状态管理
│   │   └── chat.js       # 聊天状态
│   ├── views/            # 页面
│   │   ├── Home.vue      # 首页
│   │   └── History.vue   # 历史记录
│   ├── App.vue           # 根组件
│   ├── main.js           # 入口文件
│   └── router.js         # 路由配置
├── index.html
├── package.json
└── vite.config.js
```

## 功能特性

- 智能对话界面
- Markdown消息渲染
- 结构化数据展示（表格、图表）
- 会话历史管理
- 快捷提问按钮
- 响应式布局
