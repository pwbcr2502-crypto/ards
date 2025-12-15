# ARDS Frontend - 自动报表数据系统前端

基于 React + TypeScript + Ant Design + Vite 构建的现代化前端应用。

## 技术栈

- **React 18** - 用户界面框架
- **TypeScript** - 类型安全
- **Ant Design 5** - UI 组件库
- **React Router 6** - 路由管理
- **Zustand** - 状态管理
- **Axios** - HTTP 客户端
- **Monaco Editor** - SQL 编辑器
- **Day.js** - 日期处理
- **Vite** - 构建工具

## 功能模块

### 1. 仪表盘
- 数据统计卡片
- 最近执行记录
- 系统概览

### 2. 数据源管理
- 支持多种数据库类型（MySQL, PostgreSQL, Oracle, SQL Server, SQLite）
- 连接测试
- CRUD 操作
- 状态管理

### 3. SQL 脚本
- Monaco 编辑器，支持 SQL 语法高亮
- 参数化脚本
- 脚本测试
- 版本管理

### 4. 报表任务
- 4 步向导创建任务
- 多种调度类型（一次性、每天、每周、每月、Cron）
- 参数配置
- 导出格式选择（Excel, CSV, PDF）
- 邮件通知

### 5. 执行历史
- 执行记录查询
- 状态监控
- 报表下载
- 错误重试

### 6. 系统设置
- SMTP 邮件配置
- 系统参数配置

## 目录结构

```
frontend/
├── src/
│   ├── api/              # API 接口
│   │   ├── index.ts      # Axios 实例配置
│   │   ├── auth.ts       # 认证接口
│   │   ├── datasource.ts # 数据源接口
│   │   ├── script.ts     # 脚本接口
│   │   ├── task.ts       # 任务接口
│   │   └── execution.ts  # 执行接口
│   ├── components/       # 组件
│   │   ├── layout/       # 布局组件
│   │   │   ├── MainLayout.tsx
│   │   │   ├── Sidebar.tsx
│   │   │   └── Header.tsx
│   │   └── common/       # 通用组件
│   │       ├── StatusTag.tsx
│   │       ├── StatCards.tsx
│   │       └── FilterBar.tsx
│   ├── pages/            # 页面
│   │   ├── auth/         # 认证页面
│   │   ├── dashboard/    # 仪表盘
│   │   ├── datasource/   # 数据源
│   │   ├── script/       # 脚本
│   │   ├── task/         # 任务
│   │   ├── execution/    # 执行
│   │   └── settings/     # 设置
│   ├── stores/           # 状态管理
│   │   └── userStore.ts  # 用户状态
│   ├── types/            # TypeScript 类型
│   │   ├── common.ts
│   │   ├── datasource.ts
│   │   ├── script.ts
│   │   └── task.ts
│   ├── styles/           # 样式
│   │   └── global.css
│   ├── App.tsx           # 应用主组件
│   └── main.tsx          # 应用入口
├── index.html            # HTML 模板
├── vite.config.ts        # Vite 配置
├── tsconfig.json         # TypeScript 配置
└── package.json          # 依赖配置
```

## 快速开始

### 安装依赖

```bash
npm install
```

### 开发模式

```bash
npm run dev
```

应用将在 `http://localhost:3000` 启动。

### 构建生产版本

```bash
npm run build
```

### 预览生产构建

```bash
npm run preview
```

## API 配置

默认 API 地址为 `http://localhost:8000`，可以在 `vite.config.ts` 中修改代理配置：

```typescript
server: {
  port: 3000,
  proxy: {
    '/api': {
      target: 'http://localhost:8000',
      changeOrigin: true
    }
  }
}
```

## 环境变量

创建 `.env` 文件配置环境变量：

```env
VITE_API_BASE_URL=/api
```

## 安全特性

- JWT Token 认证
- 请求拦截器自动添加 Token
- 401 自动跳转登录
- XSS 防护
- CSRF 防护

## 响应式设计

- 支持桌面端和移动端
- 自适应布局
- 可折叠侧边栏

## 浏览器支持

- Chrome (最新版)
- Firefox (最新版)
- Safari (最新版)
- Edge (最新版)

## License

MIT
