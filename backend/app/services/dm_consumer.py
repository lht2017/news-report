"""
董秘问答消费者
消费Redis Stream中的董秘问答数据，完成敏感词识别后入库
"""
import asyncio
from datetime import datetime, timezone
from typing import Dict, List
from loguru import logger

from app.services.base_consumer import BaseConsumer
from app.services.cleaner import DataCleaner, DedupChecker
from app.nlp.sensitive_detector import SensitiveDetector, get_detector
from app.core.database import get_mongo_db, get_redis


class DmConsumer(BaseConsumer):
    """
    董秘问答消费者
    
    处理流程:
    1. 消费Redis Stream消息
    2. 数据清洗
    3. 二次去重
    4. 敏感词识别
    5. 入库MongoDB
    6. 缓存高优先级数据
    """
    
    def __init__(self, batch_size: int = 20):
        super().__init__(
            stream_key="stream:dm",
            consumer_group="dm_processors",
            consumer_name=f"dm_consumer_{datetime.now().strftime('%H%M%S')}",
            batch_size=batch_size,
        )
        
        self.cleaner = DataCleaner()
        self.dedup = DedupChecker()
        self.detector: SensitiveDetector = get_detector()
        
        self._mongo_db = None
    
    async def _get_mongo(self):
        """获取MongoDB数据库"""
        if self._mongo_db is None:
            self._mongo_db = get_mongo_db()
        return self._mongo_db
    
    async def process(self, message: Dict) -> bool:
        """
        处理董秘问答消息
        
        Args:
            message: 原始问答数据
            
        Returns:
            是否处理成功
        """
        try:
            # 1. 数据清洗
            cleaned_data = self.cleaner.clean_dm(message)
            
            # 2. 二次去重
            content_hash = DataCleaner.generate_content_hash(cleaned_data, "dm")
            if await self.dedup.is_duplicate(content_hash, "dm"):
                logger.debug(f"问答重复，跳过: {cleaned_data.get('question', '')[:30]}")
                return True
            
            # 3. 敏感词识别
            text = f"{cleaned_data.get('question', '')} {cleaned_data.get('answer', '')}"
            sensitive_tags = self.detector.get_tags(text, min_level=3)
            cleaned_data["sensitiveTags"] = sensitive_tags
            
            # 4. 判断是否高优先级
            is_high_priority = self.detector.is_high_priority(text, threshold=4)
            cleaned_data["isHighPriority"] = is_high_priority
            
            # 5. 入库MongoDB
            await self._save_to_mongo(cleaned_data)
            
            # 6. 缓存高优先级数据
            if is_high_priority:
                await self._cache_hot_dm(cleaned_data)
            
            stock_info = cleaned_data.get("stock", {})
            logger.info(
                f"问答处理完成: {stock_info.get('name', '')} - "
                f"{cleaned_data.get('question', '')[:20]} [高优先级:{is_high_priority}]"
            )
            return True
            
        except Exception as e:
            logger.error(f"问答处理失败: {e}")
            return False
    
    async def _save_to_mongo(self, data: Dict) -> None:
        """保存到MongoDB"""
        db = await self._get_mongo()
        collection = db["dm_interactions"]
        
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
    
    async def _cache_hot_dm(self, data: Dict) -> None:
        """缓存高优先级问答"""
        try:
            import json
            
            redis = get_redis()
            
            # 序列化时间
            cache_data = data.copy()
            for key in ["questionTime", "answerTime", "createdAt", "updatedAt"]:
                if key in cache_data and isinstance(cache_data[key], datetime):
                    cache_data[key] = cache_data[key].isoformat()
            
            await redis.lpush("cache:hot_dm", json.dumps(cache_data, ensure_ascii=False))
            await redis.ltrim("cache:hot_dm", 0, 99)  # 保留最近100条
            await redis.expire("cache:hot_dm", 300)  # 5分钟过期
            
            logger.debug(f"缓存高优先级问答: {data.get('id')}")
        except Exception as e:
            logger.error(f"缓存高优先级问答失败: {e}")


async def run_dm_consumer():
    """运行董秘问答消费者"""
    consumer = DmConsumer()
    await consumer.run()


if __name__ == "__main__":
    asyncio.run(run_dm_consumer())
