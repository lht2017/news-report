"""
订阅监听服务
监听MongoDB变更，触发推送
"""
import asyncio
from typing import Optional, List, Dict, Any
from datetime import datetime, timezone
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from loguru import logger

from app.core.config import settings
from app.core.database import get_redis, get_mongodb
from app.services.push_service import push_service


class SubscribeListener:
    """订阅监听服务"""
    
    def __init__(self):
        self._redis = None
        self._db: Optional[AsyncIOMotorDatabase] = None
        self._running = False
    
    async def _get_redis(self):
        """获取Redis客户端"""
        if self._redis is None:
            self._redis = get_redis()
        return self._redis
    
    async def _get_db(self) -> AsyncIOMotorDatabase:
        """获取MongoDB数据库"""
        if self._db is None:
            self._db = get_mongodb()
        return self._db
    
    async def start(self):
        """启动监听服务"""
        self._running = True
        logger.info("订阅监听服务启动")
        
        tasks = [
            self.watch_news_changes(),
            self.watch_dm_changes(),
        ]
        
        await asyncio.gather(*tasks, return_exceptions=True)
    
    async def stop(self):
        """停止监听服务"""
        self._running = False
        logger.info("订阅监听服务停止")
    
    async def watch_news_changes(self):
        """监听新闻集合变更"""
        try:
            db = await self._get_db()
            collection = db["news"]
            
            pipeline = [
                {"$match": {"operationType": {"$in": ["insert"]}}}
            ]
            
            async with collection.watch(pipeline) as stream:
                async for change in stream:
                    if not self._running:
                        break
                    
                    try:
                        news_doc = change.get("fullDocument", {})
                        await self.process_new_news(news_doc)
                    except Exception as e:
                        logger.error(f"处理新闻变更异常: {e}")
                        
        except Exception as e:
            logger.error(f"监听新闻变更异常: {e}")
            if self._running:
                await asyncio.sleep(5)
                await self.watch_news_changes()
    
    async def watch_dm_changes(self):
        """监听董秘问答集合变更"""
        try:
            db = await self._get_db()
            collection = db["dm_interactions"]
            
            pipeline = [
                {"$match": {"operationType": {"$in": ["insert"]}}}
            ]
            
            async with collection.watch(pipeline) as stream:
                async for change in stream:
                    if not self._running:
                        break
                    
                    try:
                        dm_doc = change.get("fullDocument", {})
                        await self.process_new_dm(dm_doc)
                    except Exception as e:
                        logger.error(f"处理董秘问答变更异常: {e}")
                        
        except Exception as e:
            logger.error(f"监听董秘问答变更异常: {e}")
            if self._running:
                await asyncio.sleep(5)
                await self.watch_dm_changes()
    
    async def process_new_news(self, news: Dict[str, Any]):
        """
        处理新新闻，匹配订阅并推送
        
        Args:
            news: 新闻文档
        """
        news_id = news.get("id", "")
        importance_level = news.get("importanceLevel", 3)
        tags = news.get("tags", [])
        related_stocks = news.get("relatedStocks", [])
        
        logger.info(f"处理新新闻: {news_id}, 重要性: {importance_level}")
        
        matched_users = await self.find_matched_users_for_news(
            tags=tags,
            stock_codes=[s.get("code") for s in related_stocks if s.get("code")],
        )
        
        for user_config in matched_users:
            try:
                await self.push_news_to_user(news, user_config)
            except Exception as e:
                logger.error(f"推送新闻到用户失败: {e}")
    
    async def process_new_dm(self, dm: Dict[str, Any]):
        """
        处理新董秘问答，匹配订阅并推送
        
        Args:
            dm: 董秘问答文档
        """
        dm_id = dm.get("id", "")
        stock = dm.get("stock", {})
        stock_code = stock.get("code", "")
        is_high_priority = dm.get("isHighPriority", False)
        
        logger.info(f"处理新董秘问答: {dm_id}, 股票: {stock_code}")
        
        matched_users = await self.find_matched_users_for_dm(
            stock_code=stock_code,
        )
        
        for user_config in matched_users:
            try:
                await self.push_dm_to_user(dm, user_config)
            except Exception as e:
                logger.error(f"推送董秘问答到用户失败: {e}")
    
    async def find_matched_users_for_news(
        self,
        tags: List[str],
        stock_codes: List[str],
    ) -> List[Dict[str, Any]]:
        """
        查找匹配新闻订阅的用户
        
        Args:
            tags: 新闻标签
            stock_codes: 关联股票代码
        
        Returns:
            匹配的用户配置列表
        """
        redis = await self._get_redis()
        matched_users = []
        
        try:
            user_ids = await redis.smembers("cache:push_enabled_users")
            
            for user_id in user_ids:
                user_config_key = f"cache:user_config:{user_id}"
                user_config = await redis.hgetall(user_config_key)
                
                if not user_config:
                    continue
                
                subscribed_tags_key = f"cache:user_tags:{user_id}"
                subscribed_stocks_key = f"cache:user_stocks:{user_id}"
                
                subscribed_tags = await redis.smembers(subscribed_tags_key)
                subscribed_stocks = await redis.smembers(subscribed_stocks_key)
                
                tag_matched = bool(set(tags) & subscribed_tags)
                stock_matched = bool(set(stock_codes) & subscribed_stocks)
                
                if tag_matched or stock_matched:
                    matched_users.append({
                        "user_id": user_id,
                        "webhook_url": user_config.get("webhook_url"),
                        "push_level": int(user_config.get("push_level", 3)),
                        "push_time_start": user_config.get("push_time_start", "09:00"),
                        "push_time_end": user_config.get("push_time_end", "21:00"),
                        "enabled": user_config.get("enabled", "true") == "true",
                        "matched_tags": list(set(tags) & subscribed_tags),
                        "matched_stocks": list(set(stock_codes) & subscribed_stocks),
                    })
                    
        except Exception as e:
            logger.error(f"查找匹配用户异常: {e}")
        
        return matched_users
    
    async def find_matched_users_for_dm(
        self,
        stock_code: str,
    ) -> List[Dict[str, Any]]:
        """
        查找匹配董秘问答订阅的用户
        
        Args:
            stock_code: 股票代码
        
        Returns:
            匹配的用户配置列表
        """
        redis = await self._get_redis()
        matched_users = []
        
        try:
            user_ids = await redis.smembers("cache:push_enabled_users")
            
            for user_id in user_ids:
                user_config_key = f"cache:user_config:{user_id}"
                user_config = await redis.hgetall(user_config_key)
                
                if not user_config:
                    continue
                
                subscribed_stocks_key = f"cache:user_stocks:{user_id}"
                subscribed_stocks = await redis.smembers(subscribed_stocks_key)
                
                if stock_code in subscribed_stocks:
                    matched_users.append({
                        "user_id": user_id,
                        "webhook_url": user_config.get("webhook_url"),
                        "push_level": int(user_config.get("push_level", 3)),
                        "push_time_start": user_config.get("push_time_start", "09:00"),
                        "push_time_end": user_config.get("push_time_end", "21:00"),
                        "enabled": user_config.get("enabled", "true") == "true",
                    })
                    
        except Exception as e:
            logger.error(f"查找匹配用户异常: {e}")
        
        return matched_users
    
    async def push_news_to_user(
        self,
        news: Dict[str, Any],
        user_config: Dict[str, Any],
    ):
        """
        推送新闻到用户
        
        Args:
            news: 新闻数据
            user_config: 用户配置
        """
        user_id = user_config.get("user_id")
        webhook_url = user_config.get("webhook_url")
        push_level = user_config.get("push_level", 3)
        news_level = news.get("importanceLevel", 3)
        
        if not webhook_url:
            return
        
        if news_level < push_level:
            logger.debug(f"新闻重要性{news_level}低于用户配置{push_level}，跳过推送")
            return
        
        if not await push_service.check_push_time(
            user_config.get("push_time_start", "09:00"),
            user_config.get("push_time_end", "21:00"),
        ):
            logger.debug(f"当前时间不在用户推送时间范围内，跳过推送")
            return
        
        matched_tags = user_config.get("matched_tags", [])
        matched_stocks = user_config.get("matched_stocks", [])
        
        push_type = "tag" if matched_tags else "stock"
        target_id = matched_tags[0] if matched_tags else (matched_stocks[0] if matched_stocks else "")
        
        if not await push_service.check_push_frequency(user_id, push_type, target_id):
            logger.debug(f"推送频率限制，跳过推送")
            return
        
        success = await push_service.push_flash_news(webhook_url, news)
        
        if success:
            logger.info(f"新闻推送成功: 用户={user_id}, 新闻={news.get('id')}")
        else:
            logger.error(f"新闻推送失败: 用户={user_id}, 新闻={news.get('id')}")
    
    async def push_dm_to_user(
        self,
        dm: Dict[str, Any],
        user_config: Dict[str, Any],
    ):
        """
        推送董秘问答到用户
        
        Args:
            dm: 董秘问答数据
            user_config: 用户配置
        """
        user_id = user_config.get("user_id")
        webhook_url = user_config.get("webhook_url")
        stock_code = dm.get("stock", {}).get("code", "")
        
        if not webhook_url:
            return
        
        if not await push_service.check_push_time(
            user_config.get("push_time_start", "09:00"),
            user_config.get("push_time_end", "21:00"),
        ):
            logger.debug(f"当前时间不在用户推送时间范围内，跳过推送")
            return
        
        if not await push_service.check_push_frequency(user_id, "dm", stock_code):
            logger.debug(f"推送频率限制，跳过推送")
            return
        
        success = await push_service.push_dm_interaction(webhook_url, dm)
        
        if success:
            logger.info(f"董秘问答推送成功: 用户={user_id}, 问答={dm.get('id')}")
        else:
            logger.error(f"董秘问答推送失败: 用户={user_id}, 问答={dm.get('id')}")


subscribe_listener = SubscribeListener()
