<img width="3268" height="1678" alt="image" src="https://github.com/user-attachments/assets/7fc26015-e6a7-4cd9-ac81-c268b5dcd6f0" />
# 财经快讯

专业财经实时消息聚合与推送平台，面向 A 股投资者，提供财经新闻聚合、董秘互动监控、分级推送通知等功能。

## 技术栈

**前端**
- Next.js 14 (App Router) + React 18 + TypeScript
- Tailwind CSS v4
- Capacitor 6.x（移动端打包）

**后端**
- Python 3.11 + FastAPI
- PostgreSQL 15（结构化数据）
- MongoDB 7（文档数据）
- Redis 7（消息队列 + 缓存）

## 项目结构

```
├── src/                    # 前端源码
│   ├── app/                # 页面路由
│   ├── components/         # 组件
│   ├── lib/api/            # API 客户端
│   ├── mock/               # Mock 数据
│   ├── hooks/              # 自定义 Hooks
│   └── types/              # 类型定义
├── backend/                # 后端源码
│   ├── app/
│   │   ├── api/v1/         # API 路由
│   │   ├── services/       # 业务逻辑
│   │   ├── spiders/        # 爬虫（适配器模式）
│   │   ├── nlp/            # NLP 处理（分类/评级/敏感词）
│   │   ├── tasks/          # 定时任务
│   │   └── templates/push/ # 推送模板
│   ├── data/               # 静态数据（敏感词/主题标签/交易日历）
│   └── docker-compose.yml
└── package.json
```

## 快速开始

### 前端

```bash
npm install
npm run dev          # http://localhost:3000
```

### 后端

```bash
cd backend
cp .env.example .env  # 编辑配置
docker-compose up -d  # 启动 PostgreSQL、MongoDB、Redis
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

## 数据流

```
定时爬虫 → Redis Streams → Consumer 消费 → NLP 处理
    → MongoDB（新闻/互动）+ PostgreSQL（股票/订阅）
    → FastAPI API → 前端展示
    → 定时推送（早/午/晚报）→ 企业微信
```

## 主要功能

- 实时财经新闻聚合与分级（1-5星重要度）
- 董秘互动监控与敏感词检测
- 多维度筛选（标签、来源、重要度）
- 暗色模式 / 响应式布局
- PWA + Capacitor 原生打包
- 企业微信推送通知

## License

Private
