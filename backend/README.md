# 财经资讯聚合平台 - 项目总结

## 项目概述

本项目是一个专业财经实时消息聚合与推送平台，核心面向A股投资者。后端服务采用 FastAPI + PostgreSQL + MongoDB + Redis 抐技术栈， 宔 模块 | 说明 |
|------|------|
| FastAPI | 异步Web框架 |
| SQLAlchemy 2.0 | 异步ORM |
| Motor | 异步MongoDB驱动 |
| Redis | 异步缓存/消息队列 |
| APScheduler | 异步定时任务 |
| Jinja2 | 模板渲染 |
| aiohttp | 异步HTTP客户端 |

## 项目结构

```
backend/
├── app/
│   ├── api/                  # API路由
│   │   ├── v1/
│   │   │   ├── news.py
│   │   │   ├── dm.py
│   │   │   ├── stocks.py
│   │   │   ├── subscribes.py
│   │   │   └── user.py
│   ├── core/                 # 核心配置
│   │   ├── config.py
│   │   └── database.py
│   ├── models/                # 数据模型
│   │   ├── postgres.py
│   │   └── schemas.py
│   ├── services/              # 业务服务
│   │   ├── news_service.py
│   │   ├── dm_service.py
│   │   ├── stock_service.py
│   │   ├── subscribe_service.py
│   │   ├── user_service.py
│   │   ├── push_service.py
│   │   └── subscribe_listener.py
│   ├── tasks/                 # 定时任务
│   │   ├── scheduler.py
│   │   ├── crawler_tasks.py
│   │   ├── push_tasks.py
│   │   └── cleanup_tasks.py
│   ├── templates/push/        # 推送模板
│   │   ├── flash_news.md
│   │   ├── dm_interaction.md
│   │   ├── morning_report.md
│   │   ├── noon_report.md
│   │   ├── evening_report.md
│   │   └── subscription_alert.md
│   └── main.py
├── data/
│   ├── trading_calendar.csv  # 交易日历
│   ├── topic_tags.csv
│   └── sensitive_words.csv
├── scripts/
│   └── create_indexes.py
├── docs/
│   ├── API_TEST.md
│   ├── DEPLOY_BACKEND.md
│   ├── DEPLOY_FRONTEND.md
│   └── VERIFICATION_CHECKLIST.md
├── docker-compose.yml
├── docker-compose.prod.yml
├── Dockerfile
├── nginx.conf
├── prometheus.yml
├── requirements.txt
└── .env.example
```

## API端点

| 模块 | 端点 | 说明 |
|------|------|------|
| 新闻 | GET /api/v1/news/list | 新闻列表 |
| | GET /api/v1/news/{id} | 新闻详情 |
| | GET /api/v1/news/{id}/related | 相关新闻 |
| | GET /api/v1/news/flash/list | 快讯列表 |
| | GET /api/v1/news/hot/list | 癞点新闻 |
| 董秘问答 | GET /api/v1/dm/list | 问答列表 |
| | GET /api/v1/dm/{id} | 问答详情 |
| | GET /api/v1/dm/stock/{code} | 股票问答 |
| | GET /api/v1/dm/hot/list | 热点问答 |
| 股票 | GET /api/v1/stocks/list | 股票列表 |
| | GET /api/v1/stocks/{code} | 股票详情 |
| | GET /api/v1/stocks/search/keyword | 搜索股票 |
| 订阅 | GET /api/v1/subscribes/list | 订阅列表 |
| | POST /api/v1/subscribes/add | 添加订阅 |
| | DELETE /api/v1/subscribes/remove | 取消订阅 |
| 用户 | GET /api/v1/user/info | 用户信息 |
| | GET/PUT /api/v1/user/push-config | 推送配置 |
| 任务 | GET /tasks | 任务列表 |
| | POST /tasks/{id}/pause | 暂停任务 |
| | POST /tasks/{id}/resume | 恢复任务 |

## 核心功能

### 1. 数据采集
- 多平台爬虫适配器（东方财富、同花顺等）
- 噪量时间+内容哈希去重
- Redis Stream消息队列

### 2. 智能处理
- jieba中文分词
- 题材分类（关键词匹配）
- 重要性评级（1-5星）
- 敏感词检测

### 3. 数据存储
- PostgreSQL: 股票基础信息、用户订阅、推送配置
- MongoDB: 新闻内容、董秘问答
- Redis: 缓存、消息队列

### 4. 消息推送
- 企业微信群机器人
- 触发式推送（订阅更新）
- 定时播报（早报/午盘/晚报）
- 分级推送（重要性过滤）
- 频率控制（防刷屏）

### 5. 定时任务
- 爬虫调度（每分钟）
- 早报推送（交易日08:30）
- 午盘推送（交易日11:30）
- 晚报推送（交易日17:30）
- 缓存清理（每小时）
- 日志清理（每天03:00）

## 部署方式

### 开发环境
```bash
# 启动数据库
docker-compose up -d

# 启动API
uvicorn app.main:app --reload --port 8000
```

### 生产环境
```bash
# 配置环境变量
cp .env.prod.example .env.prod

# 启动所有服务
docker-compose -f docker-compose.prod.yml up -d --build

# 查看服务状态
docker-compose -f docker-compose.prod.yml ps
```

## 监控访问
- API文档: http://localhost:8000/docs
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3000

## 注意事项
1. 生产环境必须修改所有密码配置
2. 必须配置SSL证书
3. 数据库端口不要对外暴露
4. 定期备份数据
