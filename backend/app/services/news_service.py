"""
新闻服务层
处理新闻相关的业务逻辑，支持Redis缓存
"""
import json
from datetime import datetime, timezone
from typing import List, Optional, Dict, Any
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.models.schemas import NewsItemResponse, PaginatedResponse, StockItem
from app.core.database import get_redis


class NewsService:
    """新闻服务"""
    
    def __init__(self, db: AsyncIOMotorDatabase):
        self.collection = db["news"]
        self._redis = None
    
    async def _get_redis(self):
        """获取Redis客户端"""
        if self._redis is None:
            self._redis = get_redis()
        return self._redis
    
    async def _get_from_cache(self, key: str) -> Optional[dict]:
        """从Redis缓存获取数据"""
        try:
            redis = await self._get_redis()
            data = await redis.get(key)
            if data:
                return json.loads(data)
        except Exception:
            pass
        return None
    
    async def _set_to_cache(self, key: str, data: Any, ttl: int = 300) -> None:
        """设置Redis缓存"""
        try:
            redis = await self._get_redis()
            await redis.setex(key, ttl, json.dumps(data, ensure_ascii=False, default=str))
        except Exception:
            pass
    
    async def get_news_list(
        self,
        page: int = 1,
        page_size: int = 20,
        tag: Optional[str] = None,
        source: Optional[str] = None,
        importance: Optional[int] = None,
        keyword: Optional[str] = None,
        start_time: Optional[int] = None,
        end_time: Optional[int] = None,
        order_by: str = "publishTime",
        order: str = "desc",
    ) -> PaginatedResponse:
        """获取新闻列表"""
        query: Dict[str, Any] = {}
        
        if tag and tag != "all":
            query["tags"] = tag
        if source and source != "all":
            query["source"] = source
        if importance:
            query["importanceLevel"] = importance
        if keyword:
            query["$or"] = [
                {"title": {"$regex": keyword, "$options": "i"}},
                {"content": {"$regex": keyword, "$options": "i"}},
            ]
        if start_time or end_time:
            time_query: Dict[str, Any] = {}
            if start_time:
                time_query["$gte"] = datetime.fromtimestamp(start_time / 1000, tz=timezone.utc)
            if end_time:
                time_query["$lte"] = datetime.fromtimestamp(end_time / 1000, tz=timezone.utc)
            query["publishTime"] = time_query
        
        total = await self.collection.count_documents(query)
        skip = (page - 1) * page_size
        
        sort_direction = -1 if order == "desc" else 1
        sort_field = "publishTime" if order_by == "publishTime" else "importanceLevel"
        
        cursor = self.collection.find(query).sort(sort_field, sort_direction).skip(skip).limit(page_size)
        news_list = await cursor.to_list(length=page_size)
        
        items = []
        for news in news_list:
            items.append(self._format_news_item(news).model_dump())
        
        return PaginatedResponse(
            list=items,
            total=total,
            page=page,
            page_size=page_size,
            has_more=skip + page_size < total,
        )
    
    async def get_news_by_id(self, news_id: str) -> Optional[Dict]:
        """根据ID获取新闻详情"""
        cache_key = f"cache:news:{news_id}"
        cached = await self._get_from_cache(cache_key)
        if cached:
            return cached
        
        news = await self.collection.find_one({"id": news_id})
        if news:
            result = self._format_news_item(news).model_dump()
            await self._set_to_cache(cache_key, result, ttl=300)
            return result
        return None
    
    async def get_related_news(self, news_id: str, limit: int = 10) -> List[Dict]:
        """获取相关新闻推荐"""
        current_news = await self.collection.find_one({"id": news_id})
        if not current_news:
            return []
        
        tags = current_news.get("tags", [])
        stocks = current_news.get("relatedStocks", [])
        
        or_conditions: List[Dict] = []
        
        if tags:
            or_conditions.append({"tags": {"$in": tags}})
        
        if stocks:
            stock_codes = [s.get("code") for s in stocks if s.get("code")]
            if stock_codes:
                or_conditions.append({"relatedStocks.code": {"$in": stock_codes}})
        
        if or_conditions:
            query = {
                "id": {"$ne": news_id},
                "$or": or_conditions,
            }
        else:
            query = {"id": {"$ne": news_id}}
        
        cursor = self.collection.find(query).sort("publishTime", -1).limit(limit)
        news_list = await cursor.to_list(length=limit)
        
        return [self._format_news_item(n).model_dump() for n in news_list]
    
    async def get_flash_news(self, limit: int = 10) -> List[Dict]:
        """获取快讯列表"""
        cache_key = "cache:flash_news"
        cached = await self._get_from_cache(cache_key)
        if cached:
            return cached[:limit]
        
        cursor = self.collection.find({"isFlash": True}).sort("publishTime", -1).limit(limit)
        news_list = await cursor.to_list(length=limit)
        
        items = [self._format_news_item(n).model_dump() for n in news_list]
        
        if items:
            await self._set_to_cache(cache_key, items, ttl=60)
        
        return items
    
    async def get_hot_news(self, limit: int = 20) -> List[Dict]:
        """获取热点新闻（5星重大消息）"""
        try:
            redis = await self._get_redis()
            cached = await redis.lrange("cache:hot_news", 0, limit - 1)
            if cached:
                return [json.loads(item) for item in cached]
        except Exception:
            pass
        
        query = {"importanceLevel": 5}
        cursor = self.collection.find(query).sort("publishTime", -1).limit(limit)
        news_list = await cursor.to_list(length=limit)
        
        return [self._format_news_item(n).model_dump() for n in news_list]
    
    async def get_all_tags(self) -> List[str]:
        """获取所有标签"""
        cache_key = "cache:all_tags"
        cached = await self._get_from_cache(cache_key)
        if cached:
            return cached
        
        tags = await self.collection.distinct("tags")
        result = sorted([t for t in tags if t])
        
        await self._set_to_cache(cache_key, result, ttl=3600)
        return result
    
    async def get_all_sources(self) -> List[str]:
        """获取所有来源"""
        cache_key = "cache:all_sources"
        cached = await self._get_from_cache(cache_key)
        if cached:
            return cached
        
        sources = await self.collection.distinct("source")
        result = sorted([s for s in sources if s])
        
        await self._set_to_cache(cache_key, result, ttl=3600)
        return result
    
    def _format_news_item(self, news: dict) -> NewsItemResponse:
        """格式化新闻数据"""
        publish_time = news.get("publishTime", datetime.now())
        if isinstance(publish_time, datetime):
            timestamp = int(publish_time.timestamp() * 1000)
        else:
            timestamp = int(publish_time)
        
        related_stocks = []
        for stock in news.get("relatedStocks", []):
            related_stocks.append(StockItem(
                code=stock.get("code", ""),
                name=stock.get("name", ""),
                market=stock.get("market", "SZ"),
            ))
        
        return NewsItemResponse(
            id=news.get("id", ""),
            title=news.get("title", ""),
            content=news.get("content", ""),
            summary=news.get("summary", ""),
            source=news.get("source", ""),
            source_logo=news.get("sourceLogo", ""),
            publish_time=timestamp,
            tags=news.get("tags", []),
            related_stocks=related_stocks,
            original_url=news.get("originalUrl", ""),
            importance_level=news.get("importanceLevel", 3),
            is_flash=news.get("isFlash", False),
        )
