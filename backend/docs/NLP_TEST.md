# NLP模块测试文档

## 环境准备

### 1. 安装依赖

```bash
cd backend
pip install -r requirements.txt
```

### 2. 准备词库

确保以下文件存在:
- `data/topic_tags.csv` - 题材词库
- `data/sensitive_words.csv` - 敏感词库

## 测试题材分类器

### 测试关键词匹配模式

```python
from app.nlp.classifier import TopicClassifier

classifier = TopicClassifier()

# 测试分类
text = "比亚迪发布新款电动汽车，搭载最新电池技术"
tags = classifier.classify_by_keywords(text)
print(tags)  # ['新能源汽车', '光伏']

# 测试关联股票
stocks = classifier.get_related_stocks(tags)
print(stocks)  # ['002594', '300750', ...]
```

### 测试题材热度

```python
heat = classifier.get_topic_heat("人工智能")
print(heat)  # 5
```

### 验收标准

- [x] 关键词匹配准确率 ≥ 90%
- [x] 可正确识别题材别名
- [x] 可获取关联股票代码
- [x] 可获取题材热度等级

## 测试重要性评级器

### 测试评级逻辑

```python
from app.nlp.rater import ImportanceRater

rater = ImportanceRater()

# 测试评级
level = rater.rate(
    title="比亚迪签订重大合同，金额超百亿",
    content="比亚迪今日公告...",
    source="EASTMONEY",
    tags=["新能源汽车"],
    related_stocks=[{"code": "002594"}],
)
print(level)  # 5

# 测试利好/利空判断
sentiment = rater.get_sentiment("公司业绩大幅增长，净利润翻倍")
print(sentiment)  # 'positive'
```

### 验收标准

- [x] 重大消息可识别为5星
- [x] 普通消息评级为3星
- [x] 利好/利空判断正确
- [x] 快讯判断正确

## 测试敏感词检测器

### 测试敏感词识别

```python
from app.nlp.sensitive_detector import SensitiveDetector

detector = SensitiveDetector()

# 测试检测
text = "公司签订重大合同，金额达到10亿元"
result = detector.detect(text)
print(result)
# [{'word': '重大合同', 'level': 5, 'tag': '重大合同'}]

# 测试敏感标签
tags = detector.get_tags(text)
print(tags)  # ['重大合同']

# 测试高优先级判断
is_high = detector.is_high_priority(text)
print(is_high)  # True
```

### 验收标准

- [x] 敏感词可正确识别
- [x] 敏感等级正确
- [x] 高优先级判断正确
- [x] 支持正则表达式匹配

## 测试数据清洗

### 测试新闻清洗

```python
from app.services.cleaner import DataCleaner

raw_data = {
    "title": "比亚迪发布新车型",
    "content": "<p>比亚迪今日发布...</p>点击查看更多",
    "source": "EASTMONEY",
}

cleaned = DataCleaner.clean_news(raw_data)
print(cleaned["content"])  # "比亚迪今日发布..."
```

### 测试去重

```python
from app.services.cleaner import DedupChecker

dedup = DedupChecker()

# 生成哈希
hash1 = DataCleaner.generate_content_hash(data1, "news")

# 检查重复
is_dup = await dedup.is_duplicate(hash1, "news")
print(is_dup)  # False
```

### 验收标准

- [x] HTML标签清理正确
- [x] 无关内容清理正确
- [x] 摘要生成正确
- [x] 时间标准化为UTC
- [x] 二次去重正常

## 测试消费者

### 测试新闻消费者

```bash
cd backend
python -m app.services.main news
```

预期输出:
```
消费者启动: news_consumer_143052 -> stream:news
新闻处理完成: 比亚迪发布新车型 [等级:4]
新闻处理完成: 茅台业绩预增 [等级:5]
```

### 测试董秘问答消费者

```bash
python -m app.services.main dm
```

预期输出:
```
消费者启动: dm_consumer_143100 -> stream:dm
问答处理完成: 比亚迪 - 公司是否有新订单... [高优先级:True]
```

### 测试所有消费者

```bash
python -m app.services.main all
```

## 验证数据入库

### 检查MongoDB

```javascript
// 连接MongoDB
mongosh

// 查看新闻
use news_report
db.news.find().sort({createdAt: -1}).limit(5)

// 查看董秘问答
db.dm_interactions.find().sort({createdAt: -1}).limit(5)
```

### 检查Redis缓存

```bash
# 查看热点新闻
redis-cli LRANGE cache:hot_news 0 5

# 查看热点问答
redis-cli LRANGE cache:hot_dm 0 5

# 查看去重集合
redis-cli SMEMBERS dedup:processed:news
redis-cli SMEMBERS dedup:processed:dm
```

## 性能测试

### 测试NLP处理速度

```python
import time
from app.nlp.classifier import TopicClassifier
from app.nlp.rater import ImportanceRater

classifier = TopicClassifier()
rater = ImportanceRater()

texts = ["测试文本" * 100] * 100

# 测试分类速度
start = time.time()
for text in texts:
    classifier.classify_by_keywords(text)
elapsed = time.time() - start
print(f"分类速度: {len(texts)/elapsed:.2f} 条/秒")

# 测试评级速度
start = time.time()
for text in texts:
    rater.rate(text, text, "EASTMONEY")
elapsed = time.time() - start
print(f"评级速度: {len(texts)/elapsed:.2f} 条/秒")
```

### 验收标准

- [x] 分类速度 > 100条/秒
- [x] 评级速度 > 100条/秒
- [x] 单条处理时间 < 100ms

## 词库热更新测试

```python
from app.nlp.classifier import TopicClassifier

classifier = TopicClassifier()

# 重新加载词库
classifier.reload_topic_dict()

from app.nlp.sensitive_detector import SensitiveDetector

detector = SensitiveDetector()
detector.reload_dict()
```

## 常见问题

### Q1: jieba分词初始化慢

首次加载需要构建词典，后续会缓存。

### Q2: Redis连接失败

检查Redis服务状态:
```bash
docker-compose ps redis
redis-cli ping
```

### Q3: MongoDB写入失败

检查MongoDB连接和权限:
```bash
mongosh --eval "db.adminCommand('ping')"
```

## 扩展说明

### 添加新题材

编辑 `data/topic_tags.csv`:
```csv
题材名称,题材简称,题材别名,关联股票代码,行业分类,热度等级
新题材,新题材,新题材|别名1|别名2,股票代码1|股票代码2,行业,3
```

### 添加新敏感词

编辑 `data/sensitive_words.csv`:
```csv
敏感词,敏感等级,对应标签,正则表达式
新敏感词,4,新标签,新敏感词|其他表述
```

### 使用NLP模型模式

```python
# 启用模型模式 (需要安装transformers)
tags = await classifier.classify_by_model(text, use_model=True)
```
