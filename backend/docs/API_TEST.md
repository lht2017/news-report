# API 测试文档

## 概述

本文档描述了财经资讯聚合平台 API 的所有端点、请求参数和响应格式。

## 基础信息

- 基础 URL: `http://localhost:8000/api/v1`
- API 版本: v1
- 数据格式: JSON
- 字符编码: UTF-8

## 统一响应格式

所有 API 响应都遵循以下格式：

```json
{
  "code": 200,
  "message": "success",
  "data": {},
  "timestamp": 1699999999999
}
```

- `code`: 状态码 (200=成功, 400=参数错误, 404=未找到, 500=服务器错误)
- `message`: 提示信息
- `data`: 响应数据
- `timestamp`: 时间戳(毫秒)

## 分页响应格式

```json
{
  "list": [],
  "total": 100,
  "page": 1,
  "pageSize": 20,
  "hasMore": true
}
```

## 新闻 API

### 获取新闻列表

**端点**: `GET /api/v1/news/list`

**查询参数**:
- `page`: 页码 (默认: 1)
- `pageSize`: 每页数量 (默认: 20, 最大: 100)
- `tag`: 题材标签筛选
- `source`: 来源筛选
- `importance`: 重要性筛选 (1-5)
- `keyword`: 关键词搜索
- `startTime`: 开始时间戳(ms)
- `endTime`: 结束时间戳(ms)
- `orderBy`: 排序字段 (publishTime/importanceLevel)
- `order`: 排序方式 (asc/desc, 默认: desc)

**响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "list": [
      {
        "id": "news_001",
        "title": "标题",
        "content": "内容",
        "summary": "摘要",
        "source": "来源",
        "sourceLogo": "",
        "publishTime": 1699999999999,
        "tags": ["标签1", "标签2"],
        "relatedStocks": [
          {"code": "000001", "name": "平安银行", "market": "SZ"}
        ],
        "originalUrl": "",
        "importanceLevel": 3,
        "isFlash": false
      }
    ],
    "total": 100,
    "page": 1,
    "pageSize": 20,
    "hasMore": true
  },
  "timestamp": 1699999999999
}
```

### 获取新闻详情

**端点**: `GET /api/v1/news/{news_id}`

**路径参数**:
- `news_id`: 新闻ID

### 获取相关新闻

**端点**: `GET /api/v1/news/{news_id}/related`

**查询参数**:
- `limit`: 数量限制 (默认: 10, 最大: 50)

### 获取快讯列表

**端点**: `GET /api/v1/news/flash/list`

**查询参数**:
- `limit`: 数量限制 (默认: 10, 最大: 50)

### 获取热点新闻

**端点**: `GET /api/v1/news/hot/list`

**查询参数**:
- `limit`: 数量限制 (默认: 20, 最大: 50)

### 获取所有标签

**端点**: `GET /api/v1/news/tags/all`

### 获取所有来源

**端点**: `GET /api/v1/news/sources/all`

## 董秘问答 API

### 获取董秘问答列表

**端点**: `GET /api/v1/dm/list`

**查询参数**:
- `page`: 页码 (默认: 1)
- `pageSize`: 每页数量 (默认: 20, 最大: 100)
- `stockCode`: 股票代码
- `sensitiveTag`: 敏感标签
- `market`: 市场
- `keyword`: 关键词搜索
- `isHighPriority`: 是否高优先级
- `startTime`: 开始时间戳(ms)
- `endTime`: 结束时间戳(ms)
- `orderBy`: 排序字段 (answerTime/questionTime)
- `order`: 排序方式 (asc/desc, 默认: desc)

**响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "list": [
      {
        "id": "dm_001",
        "stock": {"code": "000001", "name": "平安银行", "market": "SZ"},
        "question": "提问内容",
        "answer": "回复内容",
        "questionTime": 1699999999999,
        "answerTime": 1699999999999,
        "sensitiveTags": ["标签1"],
        "isHighPriority": false
      }
    ],
    "total": 50,
    "page": 1,
    "pageSize": 20,
    "hasMore": true
  },
  "timestamp": 1699999999999
}
```

### 获取问答详情

**端点**: `GET /api/v1/dm/{dm_id}`

### 获取股票相关问答

**端点**: `GET /api/v1/dm/stock/{stock_code}`

**查询参数**:
- `limit`: 数量限制 (默认: 10, 最大: 50)

### 获取热点问答

**端点**: `GET /api/v1/dm/hot/list`

**查询参数**:
- `limit`: 数量限制 (默认: 20, 最大: 50)

### 获取所有敏感标签

**端点**: `GET /api/v1/dm/tags/all`

### 获取所有市场

**端点**: `GET /api/v1/dm/markets/all`

## 股票 API

### 获取股票列表

**端点**: `GET /api/v1/stocks/list`

**查询参数**:
- `page`: 页码 (默认: 1)
- `pageSize`: 每页数量 (默认: 20, 最大: 100)
- `market`: 市场筛选
- `industry`: 行业筛选
- `keyword`: 关键词搜索
- `orderBy`: 排序字段 (code/name/market/industry)
- `order`: 排序方式 (asc/desc, 默认: asc)

**响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "list": [
      {"code": "000001", "name": "平安银行", "market": "SZ"}
    ],
    "total": 5000,
    "page": 1,
    "pageSize": 20,
    "hasMore": true
  },
  "timestamp": 1699999999999
}
```

### 获取股票详情

**端点**: `GET /api/v1/stocks/{stock_code}`

### 搜索股票

**端点**: `GET /api/v1/stocks/search/keyword`

**查询参数**:
- `keyword`: 关键词 (必填)
- `limit`: 数量限制 (默认: 20, 最大: 50)

### 获取所有市场

**端点**: `GET /api/v1/stocks/markets/all`

### 获取所有行业

**端点**: `GET /api/v1/stocks/industries/all`

## 订阅 API

### 获取用户订阅列表

**端点**: `GET /api/v1/subscribes/list`

**查询参数**:
- `type`: 订阅类型 (tag/stock/dm)

### 添加订阅

**端点**: `POST /api/v1/subscribes/add`

**请求体**:
```json
{
  "type": "stock",
  "targetId": "000001",
  "targetName": "平安银行"
}
```

### 取消订阅

**端点**: `DELETE /api/v1/subscribes/remove`

**请求体**:
```json
{
  "type": "stock",
  "targetId": "000001"
}
```

### 检查是否已订阅

**端点**: `GET /api/v1/subscribes/check`

**查询参数**:
- `type`: 订阅类型 (tag/stock/dm)
- `targetId`: 目标ID

### 获取订阅的股票列表

**端点**: `GET /api/v1/subscribes/stocks`

### 获取订阅的标签列表

**端点**: `GET /api/v1/subscribes/tags`

## 用户 API

### 获取用户信息

**端点**: `GET /api/v1/user/info`

### 获取推送配置

**端点**: `GET /api/v1/user/push-config`

### 更新推送配置

**端点**: `PUT /api/v1/user/push-config`

**请求体**:
```json
{
  "webhookUrl": "https://example.com/webhook",
  "pushLevel": 3,
  "pushTimeStart": "09:00",
  "pushTimeEnd": "21:00",
  "enabled": true
}
```

## 性能要求

- 热点接口响应时间 < 100ms
- 普通接口响应时间 < 500ms
- 分页查询支持大量数据
- 缓存命中率 > 80%

## 错误码说明

| 错误码 | 说明 |
|--------|------|
| 200 | 成功 |
| 400 | 参数错误 |
| 404 | 资源不存在 |
| 500 | 服务器内部错误 |

## 测试工具

推荐使用以下工具进行 API 测试：

1. **Swagger UI**: `http://localhost:8000/docs`
2. **ReDoc**: `http://localhost:8000/redoc`
3. **curl**:
   ```bash
   curl http://localhost:8000/api/v1/news/list?page=1&pageSize=20
   ```
4. **Postman**: 导入 OpenAPI 规范进行测试
