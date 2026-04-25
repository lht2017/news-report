"""
新闻消费者
消费Redis Stream中的新闻数据，完成NLP处理后入库
"""
import asyncio
from datetime import datetime, timezone
from typing import Dict, Optional
from loguru import logger

from app.services.base_consumer import BaseConsumer
from app.services.cleaner import DataCleaner, DedupChecker
from app.nlp.classifier import TopicClassifier
from app.nlp.rater import ImportanceRater
from app.core.database import get_mongo_db, get_postgres_session
from app.models.postgres import Stock
from sqlalchemy import select


class NewsConsumer(BaseConsumer):
    """
    新闻消费者
    
    处理流程:
    1. 消费Redis Stream消息
    2. 数据清洗
    3. 二次去重
    4. NLP题材分类
    5. 重要性评级
    6. 入库MongoDB
    7. 更新PostgreSQL股票表
    8. 缓存热点数据
    """
    
    def __init__(self, batch_size: int = 20):
        super().__init__(
            stream_key="stream:news",
            consumer_group="news_processors",
            consumer_name=f"news_consumer_{datetime.now().strftime('%H%M%S')}",
            batch_size=batch_size,
        )
        
        self.cleaner = DataCleaner()
        self.dedup = DedupChecker()
        self.classifier = TopicClassifier()
        self.rater = ImportanceRater()
        
        self._mongo_db = None
    
    async def _get_mongo(self):
        """获取MongoDB数据库"""
        if self._mongo_db is None:
            self._mongo_db = get_mongo_db()
        return self._mongo_db
    
    async def process(self, message: Dict) -> bool:
        """
        处理新闻消息
        
        Args:
            message: 原始新闻数据
            
        Returns:
            是否处理成功
        """
        try:
            # 1. 数据清洗
            cleaned_data = self.cleaner.clean_news(message)
            
            # 2. 二次去重
            content_hash = DataCleaner.generate_content_hash(cleaned_data, "news")
            if await self.dedup.is_duplicate(content_hash, "news"):
                logger.debug(f"新闻重复，跳过: {cleaned_data.get('title', '')[:30]}")
                return True
            
            # 3. 题材分类
            text = f"{cleaned_data.get('title', '')} {cleaned_data.get('content', '')}"
            tags = self.classifier.classify_by_keywords(text, max_tags=3)
            cleaned_data["tags"] = tags
            
            # 4. 重要性评级
            importance_level = self.rater.rate(
                title=cleaned_data.get("title", ""),
                content=cleaned_data.get("content", ""),
                source=cleaned_data.get("source", ""),
                tags=tags,
                related_stocks=cleaned_data.get("relatedStocks", []),
                topic_heat_levels={tag: self.classifier.get_topic_heat(tag) for tag in tags},
            )
            cleaned_data["importanceLevel"] = importance_level
            
            # 5. 判断是否快讯
            is_flash = self.rater.is_flash_news(
                cleaned_data.get("title", ""),
                cleaned_data.get("content", ""),
                importance_level,
            )
            cleaned_data["isFlash"] = is_flash
            
            # 6. 利好/利空判断
            sentiment = self.rater.get_sentiment(text)
            cleaned_data["sentiment"] = sentiment
            
            # 7. 关联股票补充
            related_stocks = cleaned_data.get("relatedStocks", [])
            stock_codes_from_tags = self.classifier.get_related_stocks(tags)
            for code in stock_codes_from_tags:
                if not any(s.get("code") == code for s in related_stocks):
                    related_stocks.append({"code": code, "name": "", "market": "SZ"})
            cleaned_data["relatedStocks"] = related_stocks[:5]
            
            # 8. 入库MongoDB
            await self._save_to_mongo(cleaned_data)
            
            # 9. 更新PostgreSQL股票表
            await self._update_stocks(related_stocks)
            
            # 10. 缓存热点数据
            if importance_level >= 5:
                await self._cache_hot_news(cleaned_data)
            
            logger.info(f"新闻处理完成: {cleaned_data.get('title', '')[:30]} [等级:{importance_level}]")
            return True
            
        except Exception as e:
            logger.error(f"新闻处理失败: {e}")
            return False
    
    async def _save_to_mongo(self, data: Dict) -> None:
        """保存到MongoDB"""
        db = await self._get_mongo()
        collection = db["news"]
        
        # 更新时间戳
        data["updatedAt"] = datetime.now(timezone.utc)
        if "createdAt" not in data:
            data["createdAt"] = datetime.now(timezone.utc)
        
        # Upsert
        await collection.update_one(
            {"id": data.get("id")},
            {"$set": data},
            upsert=True,
        )
    
    async def _update_stocks(self, stocks: list) -> None:
        """更新PostgreSQL股票表"""
        if not stocks:
            return
        
        try:
            async for session in get_postgres_session():
                for stock_data in stocks:
                    code = stock_data.get("code", "")
                    if not code:
                        continue
                    
                    # 检查是否存在
                    result = await session.execute(
                        select(Stock).where(Stock.code == code)
                    )
                    existing = result.scalar_one_or_none()
                    
                    if existing:
                        existing.updated_at = datetime.now(timezone.utc)
                        if stock_data.get("name"):
                            existing.name = stock_data["name"]
                    else:
                        # 插入新记录
                        new_stock = Stock(
                            code=code,
                            name=stock_data.get("name", ""),
                            market=stock_data.get("market", "SZ"),
                        )
                        session.add(new_stock)
                
                await session.commit()
                break  # 只执行一次
        except Exception as e:
            logger.error(f"更新股票表失败: {e}")
    
    async def _cache_hot_news(self, data: Dict) -> None:
        """缓存热点新闻"""
        try:
            from app.core.database import get_redis
            import json
            
            redis = get_redis()
            
            # 序列化时间
            cache_data = data.copy()
            for key in ["publishTime", "createdAt", "updatedAt"]:
                if key in cache_data and isinstance(cache_data[key], datetime):
                    cache_data[key] = cache_data[key].isoformat()
            
            await redis.lpush("cache:hot_news", json.dumps(cache_data, ensure_ascii=False))
            await redis.ltrim("cache:hot_news", 0, 99)  # 保留最近100条
            await redis.expire("cache:hot_news", 300)  # 5分钟过期
            
            logger.debug(f"缓存热点新闻: {data.get('id')}")
        except Exception as e:
            logger.error(f"缓存热点新闻失败: {e}")


async def run_news_consumer():
    """运行新闻消费者"""
    consumer = NewsConsumer()
    await consumer.run()


if __name__ == "__main__":
    asyncio.run(run_news_consumer())
