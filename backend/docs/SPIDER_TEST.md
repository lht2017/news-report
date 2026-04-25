# 爬虫测试文档

## 环境准备

### 1. 安装依赖

```bash
cd backend
pip install -r requirements.txt
playwright install chromium
```

### 2. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env 文件，配置数据库连接
```

### 3. 启动依赖服务

```bash
docker-compose up -d postgres mongodb redis
```

## 单独测试爬虫

### 测试东方财富新闻爬虫

```bash
cd backend
python -m app.spiders.main run --source EASTMONEY --limit 10
```

预期输出:
```
抓取结果:
  来源: EASTMONEY
  数据类型: news
  总数: 10
  成功: 8
  重复: 2
  失败: 0
```

### 测试东方财富董秘问答爬虫

```bash
python -m app.spiders.main run --source EASTMONEY_DM --limit 10
```

## 健康检查

### 检查所有爬虫

```bash
python -m app.spiders.main health
```

预期输出:
```
爬虫健康检查:
  EASTMONEY: ✓ 正常
  EASTMONEY_DM: ✓ 正常
```

### 检查单个爬虫

```bash
python -m app.spiders.main health --source EASTMONEY
```

## 启动调度器

```bash
python -m app.spiders.main schedule
```

输出:
```
启动爬虫调度器... (Ctrl+C 停止)
开始抓取: EASTMONEY
抓取完成 [EASTMONEY]: 成功20, 重复5, 失败0
开始抓取: EASTMONEY_DM
抓取完成 [EASTMONEY_DM]: 成功15, 重复3, 失败0
```

## 验证数据

### 1. 检查 Redis Stream

```bash
# 连接 Redis
redis-cli

# 查看新闻队列
XRANGE stream:news - +

# 查看董秘问答队列
XRANGE stream:dm - +
```

### 2. 检查 MongoDB

```javascript
// 连接 MongoDB
mongosh

// 查看新闻集合
use news_report
db.news.find().limit(5)

// 查看董秘问答集合
db.dm_interactions.find().limit(5)
```

### 3. 检查去重缓存

```bash
# Redis 中查看去重集合
redis-cli
SMEMBERS dedup:EASTMONEY
```

## 验收标准

### 1. 数据抓取正常

- [x] 爬虫可单独启动运行
- [x] 成功抓取到数据
- [x] 无报错

### 2. 增量抓取正常

- [x] 只抓取最新数据
- [x] 重复数据自动去重
- [x] 不写入消息队列

### 3. 数据解析正确

- [x] 转换为统一的业务模型
- [x] 时间格式正确 (UTC)

### 4. 消息队列写入正常

- [x] 数据成功写入 Redis Stream
- [x] 可正常读取

### 5. 爬虫调度器正常

- [x] 不同平台按配置频率抓取
- [x] 并行无阻塞

### 6. 错误处理完善

- [x] 单个平台失败不影响其他平台
- [x] 错误日志记录完整

### 7. 反爬处理有效

- [x] 可正常应对简单反爬
- [x] 请求频率控制正常

## 常见问题

### Q1: 爬虫抓取失败

检查网络连接和代理配置:
```bash
# 测试代理
curl -x http://your-proxy:port https://www.eastmoney.com
```

### Q2: Redis 连接失败

检查 Redis 服务状态:
```bash
docker-compose ps redis
redis-cli ping
```

### Q3: MongoDB 连接失败

检查 MongoDB 服务状态:
```bash
docker-compose ps mongodb
mongosh --eval "db.adminCommand('ping')"
```

## 扩展新爬虫

### 1. 创建适配器文件

在 `app/spiders/adapters/` 目录创建新文件，如 `ths.py`

### 2. 实现适配器接口

```python
from app.spiders.adapter import NewsSpiderAdapter

class ThsNewsSpider(NewsSpiderAdapter):
    @property
    def source(self) -> str:
        return "THS"
    
    @property
    def source_logo(self) -> str:
        return "https://..."
    
    async def fetch_latest_data(self, limit: int = 20) -> List[Dict]:
        # 实现抓取逻辑
        pass
    
    async def parse_data(self, raw_data: Dict) -> Optional[Dict]:
        # 实现解析逻辑
        pass
    
    async def check_health(self) -> bool:
        # 实现健康检查
        pass
```

### 3. 注册到调度器

在 `app/spiders/main.py` 中注册新爬虫:
```python
from app.spiders.adapters.ths import ThsNewsSpider

def _register_all_spiders():
    spiders = [
        EastMoneyNewsSpider(),
        EastMoneyDmSpider(),
        ThsNewsSpider(),  # 新增
    ]
    # ...
```

### 4. 配置抓取频率

在 `SpiderScheduler.frequency_config` 中添加:
```python
self.frequency_config = {
    # ...
    "THS": 60,  # 同花顺: 1分钟
}
```
