"""
董秘问答服务层
处理董秘互动相关的业务逻辑，支持Redis缓存
"""
import json
from datetime import datetime, timezone
from typing import List, Optional, Dict, Any
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.models.schemas import DmInteractionResponse, PaginatedResponse, StockItem
from app.core.database import get_redis


class DmService:
    """董秘互动服务"""
    
    def __init__(self, db: AsyncIOMotorDatabase):
        self.collection = db["dm_interactions"]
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
    
    async def get_dm_list(
        self,
        page: int = 1,
        page_size: int = 20,
        stock_code: Optional[str] = None,
        stock_name: Optional[str] = None,
        sensitive_tag: Optional[str] = None,
        market: Optional[str] = None,
        keyword: Optional[str] = None,
        is_high_priority: Optional[bool] = None,
        start_time: Optional[int] = None,
        end_time: Optional[int] = None,
        order_by: str = "answerTime",
        order: str = "desc",
    ) -> PaginatedResponse:
        """获取董秘问答列表"""
        query: Dict[str, Any] = {}
        
        if stock_code:
            query["stock.code"] = stock_code
        if stock_name:
            query["stock.name"] = {"$regex": stock_name, "$options": "i"}
        if sensitive_tag and sensitive_tag != "all":
            query["sensitiveTags"] = sensitive_tag
        if market and market != "all":
            query["stock.market"] = market
        if keyword:
            query["$or"] = [
                {"question": {"$regex": keyword, "$options": "i"}},
                {"answer": {"$regex": keyword, "$options": "i"}},
            ]
        if is_high_priority is not None:
            query["isHighPriority"] = is_high_priority
        if start_time or end_time:
            time_query: Dict[str, Any] = {}
            if start_time:
                time_query["$gte"] = datetime.fromtimestamp(start_time / 1000, tz=timezone.utc)
            if end_time:
                time_query["$lte"] = datetime.fromtimestamp(end_time / 1000, tz=timezone.utc)
            query["answerTime"] = time_query
        
        total = await self.collection.count_documents(query)
        skip = (page - 1) * page_size
        
        sort_direction = -1 if order == "desc" else 1
        sort_field = "answerTime" if order_by == "answerTime" else "questionTime"
        
        cursor = self.collection.find(query).sort(sort_field, sort_direction).skip(skip).limit(page_size)
        dm_list = await cursor.to_list(length=page_size)
        
        items = []
        for dm in dm_list:
            items.append(self._format_dm_item(dm).model_dump())
        
        return PaginatedResponse(
            list=items,
            total=total,
            page=page,
            page_size=page_size,
            has_more=skip + page_size < total,
        )
    
    async def get_dm_by_id(self, dm_id: str) -> Optional[Dict]:
        """根据ID获取问答详情"""
        cache_key = f"cache:dm:{dm_id}"
        cached = await self._get_from_cache(cache_key)
        if cached:
            return cached
        
        dm = await self.collection.find_one({"id": dm_id})
        if dm:
            result = self._format_dm_item(dm).model_dump()
            await self._set_to_cache(cache_key, result, ttl=300)
            return result
        return None
    
    async def get_stock_dm_list(self, stock_code: str, limit: int = 10) -> List[Dict]:
        """获取股票相关问答列表"""
        cache_key = f"cache:dm:stock:{stock_code}"
        cached = await self._get_from_cache(cache_key)
        if cached:
            return cached[:limit]
        
        cursor = self.collection.find({"stock.code": stock_code}).sort("answerTime", -1).limit(limit)
        dm_list = await cursor.to_list(length=limit)
        
        items = [self._format_dm_item(dm).model_dump() for dm in dm_list]
        
        if items:
            await self._set_to_cache(cache_key, items, ttl=60)
        
        return items
    
    async def get_hot_dm(self, limit: int = 20) -> List[Dict]:
        """获取热点问答（高优先级）"""
        try:
            redis = await self._get_redis()
            cached = await redis.lrange("cache:hot_dm", 0, limit - 1)
            if cached:
                return [json.loads(item) for item in cached]
        except Exception:
            pass
        
        query = {"isHighPriority": True}
        cursor = self.collection.find(query).sort("answerTime", -1).limit(limit)
        dm_list = await cursor.to_list(length=limit)
        
        return [self._format_dm_item(dm).model_dump() for dm in dm_list]
    
    async def get_all_sensitive_tags(self) -> List[str]:
        """获取所有敏感标签"""
        cache_key = "cache:all_sensitive_tags"
        cached = await self._get_from_cache(cache_key)
        if cached:
            return cached
        
        tags = await self.collection.distinct("sensitiveTags")
        result = sorted([t for t in tags if t])
        
        await self._set_to_cache(cache_key, result, ttl=3600)
        return result
    
    async def get_all_markets(self) -> List[str]:
        """获取所有市场"""
        cache_key = "cache:dm_all_markets"
        cached = await self._get_from_cache(cache_key)
        if cached:
            return cached
        
        markets = await self.collection.distinct("stock.market")
        result = sorted([m for m in markets if m])
        
        await self._set_to_cache(cache_key, result, ttl=3600)
        return result
    
    def _format_dm_item(self, dm: dict) -> DmInteractionResponse:
        """格式化问答数据"""
        stock_data = dm.get("stock", {})
        
        answer_time = dm.get("answerTime", datetime.now())
        question_time = dm.get("questionTime", datetime.now())
        
        if isinstance(answer_time, datetime):
            answer_timestamp = int(answer_time.timestamp() * 1000)
        else:
            answer_timestamp = int(answer_time)
        
        if isinstance(question_time, datetime):
            question_timestamp = int(question_time.timestamp() * 1000)
        else:
            question_timestamp = int(question_time)
        
        return DmInteractionResponse(
            id=dm.get("id", ""),
            stock=StockItem(
                code=stock_data.get("code", ""),
                name=stock_data.get("name", ""),
                market=stock_data.get("market", "SZ"),
            ),
            question=dm.get("question", ""),
            answer=dm.get("answer", ""),
            question_time=question_timestamp,
            answer_time=answer_timestamp,
            sensitive_tags=dm.get("sensitiveTags", []),
            is_high_priority=dm.get("isHighPriority", False),
        )
