"""
数据清洗模块
"""
import re
import hashlib
from datetime import datetime, timezone
from typing import Dict, Optional
from loguru import logger

from app.nlp.utils import TextProcessor, StockCodeExtractor


class DataCleaner:
    """
    数据清洗工具类
    
    功能:
    1. HTML标签清理
    2. 无关内容清理
    3. 摘要生成
    4. 时间标准化
    5. 二次去重
    """
    
    @staticmethod
    def clean_news(raw_data: Dict) -> Dict:
        """
        清洗新闻数据
        
        Args:
            raw_data: 原始新闻数据
            
        Returns:
            清洗后的数据
        """
        cleaned = raw_data.copy()
        
        # 清理标题
        title = raw_data.get("title", "")
        cleaned["title"] = TextProcessor.clean_all(title)
        
        # 清理内容
        content = raw_data.get("content", "")
        cleaned["content"] = TextProcessor.clean_all(content)
        
        # 生成摘要
        if not raw_data.get("summary"):
            cleaned["summary"] = TextProcessor.extract_summary(content, 100)
        else:
            cleaned["summary"] = TextProcessor.clean_all(raw_data["summary"])[:100]
        
        # 时间标准化
        publish_time = raw_data.get("publishTime")
        if isinstance(publish_time, str):
            from app.nlp.utils import TimeParser
            cleaned["publishTime"] = TimeParser.parse(publish_time, datetime.now(timezone.utc))
        elif isinstance(publish_time, datetime):
            if publish_time.tzinfo is None:
                cleaned["publishTime"] = publish_time.replace(tzinfo=timezone.utc)
            else:
                cleaned["publishTime"] = publish_time.astimezone(timezone.utc)
        
        # 来源Logo标准化
        if not cleaned.get("sourceLogo"):
            cleaned["sourceLogo"] = "/icons/default-source.png"
        
        return cleaned
    
    @staticmethod
    def clean_dm(raw_data: Dict) -> Dict:
        """
        清洗董秘问答数据
        
        Args:
            raw_data: 原始问答数据
            
        Returns:
            清洗后的数据
        """
        cleaned = raw_data.copy()
        
        # 清理提问
        question = raw_data.get("question", "")
        cleaned["question"] = TextProcessor.clean_all(question)
        
        # 清理回复
        answer = raw_data.get("answer", "")
        cleaned["answer"] = TextProcessor.clean_all(answer)
        
        # 时间标准化
        for time_field in ["questionTime", "answerTime"]:
            time_value = raw_data.get(time_field)
            if isinstance(time_value, str):
                from app.nlp.utils import TimeParser
                cleaned[time_field] = TimeParser.parse(time_value, datetime.now(timezone.utc))
            elif isinstance(time_value, datetime):
                if time_value.tzinfo is None:
                    cleaned[time_field] = time_value.replace(tzinfo=timezone.utc)
                else:
                    cleaned[time_field] = time_value.astimezone(timezone.utc)
        
        return cleaned
    
    @staticmethod
    def generate_content_hash(data: Dict, data_type: str = "news") -> str:
        """
        生成内容哈希
        
        Args:
            data: 数据字典
            data_type: 数据类型 ('news' 或 'dm')
            
        Returns:
            SHA256哈希值
        """
        if data_type == "news":
            title = data.get("title", "")
            publish_time = data.get("publishTime", datetime.now())
            content_prefix = data.get("content", "")[:100]
            
            time_str = publish_time.strftime("%Y-%m-%d %H:%M:%S") if isinstance(publish_time, datetime) else str(publish_time)
            content = f"{title}|{time_str}|{content_prefix}"
        else:
            question = data.get("question", "")
            answer_time = data.get("answerTime", datetime.now())
            answer_prefix = data.get("answer", "")[:100]
            
            time_str = answer_time.strftime("%Y-%m-%d %H:%M:%S") if isinstance(answer_time, datetime) else str(answer_time)
            content = f"{question}|{time_str}|{answer_prefix}"
        
        return hashlib.sha256(content.encode("utf-8")).hexdigest()


class DedupChecker:
    """
    二次去重检查器
    """
    
    def __init__(self, redis_client=None):
        self._redis = redis_client
        self._local_cache: Dict[str, set] = {}
    
    async def _get_redis(self):
        """获取Redis客户端"""
        if self._redis is None:
            from app.core.database import get_redis
            self._redis = get_redis()
        return self._redis
    
    async def is_duplicate(self, content_hash: str, data_type: str = "news", ttl: int = 86400) -> bool:
        """
        检查是否重复
        
        Args:
            content_hash: 内容哈希
            data_type: 数据类型
            ttl: 缓存过期时间(秒)
            
        Returns:
            是否重复
        """
        redis_key = f"dedup:processed:{data_type}"
        
        # 先检查本地缓存
        if redis_key in self._local_cache:
            if content_hash in self._local_cache[redis_key]:
                return True
        
        # 检查Redis
        try:
            redis = await self._get_redis()
            is_member = await redis.sismember(redis_key, content_hash)
            
            if is_member:
                # 同步到本地缓存
                if redis_key not in self._local_cache:
                    self._local_cache[redis_key] = set()
                self._local_cache[redis_key].add(content_hash)
                return True
            
            # 不重复，添加到Redis
            await redis.sadd(redis_key, content_hash)
            await redis.expire(redis_key, ttl)
            
            # 同步到本地缓存
            if redis_key not in self._local_cache:
                self._local_cache[redis_key] = set()
            self._local_cache[redis_key].add(content_hash)
            
            return False
        except Exception as e:
            logger.error(f"二次去重检查失败: {e}")
            # Redis失败时，仅使用本地缓存
            if redis_key not in self._local_cache:
                self._local_cache[redis_key] = set()
            if content_hash in self._local_cache[redis_key]:
                return True
            self._local_cache[redis_key].add(content_hash)
            return False
