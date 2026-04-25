"""
爬虫基础工具类
包含请求封装、反爬处理、去重、HTML解析、时间格式化等功能
"""
import asyncio
import hashlib
import random
import re
import json
from datetime import datetime, timezone, timedelta
from typing import Optional, List, Dict, Any
from urllib.parse import urljoin

import aiohttp
from bs4 import BeautifulSoup
from tenacity import retry, stop_after_attempt, wait_exponential
from loguru import logger

from app.core.config import settings
from app.core.database import get_redis


USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
]


class AsyncHttpClient:
    """异步HTTP客户端"""
    
    def __init__(self, proxy: Optional[str] = None, timeout: int = 30, rate_limit: float = 1.0):
        self.proxy = proxy or settings.CRAWLER_PROXY_URL
        self.timeout = aiohttp.ClientTimeout(total=timeout)
        self.rate_limit = rate_limit
        self._last_request_time = 0.0
        self._session: Optional[aiohttp.ClientSession] = None
    
    async def _get_session(self) -> aiohttp.ClientSession:
        if self._session is None or self._session.closed:
            self._session = aiohttp.ClientSession(timeout=self.timeout)
        return self._session
    
    def _get_headers(self) -> Dict[str, str]:
        return {
            "User-Agent": random.choice(USER_AGENTS),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        }
    
    async def _rate_limit_wait(self):
        if self.rate_limit > 0:
            elapsed = asyncio.get_event_loop().time() - self._last_request_time
            wait_time = (1.0 / self.rate_limit) - elapsed
            if wait_time > 0:
                await asyncio.sleep(wait_time)
        self._last_request_time = asyncio.get_event_loop().time()
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=2, max=10))
    async def get(self, url: str, headers: Optional[Dict] = None, **kwargs) -> str:
        await self._rate_limit_wait()
        session = await self._get_session()
        request_headers = self._get_headers()
        if headers:
            request_headers.update(headers)
        
        proxy = self.proxy if self.proxy else None
        async with session.get(url, headers=request_headers, proxy=proxy, **kwargs) as resp:
            resp.raise_for_status()
            return await resp.text()
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=2, max=10))
    async def get_json(self, url: str, headers: Optional[Dict] = None, **kwargs) -> Dict:
        await self._rate_limit_wait()
        session = await self._get_session()
        request_headers = self._get_headers()
        request_headers["Accept"] = "application/json"
        if headers:
            request_headers.update(headers)
        
        proxy = self.proxy if self.proxy else None
        async with session.get(url, headers=request_headers, proxy=proxy, **kwargs) as resp:
            resp.raise_for_status()
            return await resp.json()
    
    async def close(self):
        if self._session and not self._session.closed:
            await self._session.close()


class DedupHelper:
    """去重工具类"""
    
    def __init__(self, redis_client=None):
        self._redis = redis_client
        self._local_cache: Dict[str, set] = {}
    
    async def _get_redis(self):
        if self._redis is None:
            self._redis = get_redis()
        return self._redis
    
    @staticmethod
    def generate_hash(title: str, publish_time: datetime, content_prefix: str) -> str:
        time_str = publish_time.strftime("%Y-%m-%d %H:%M:%S")
        content = f"{title}|{time_str}|{content_prefix[:100]}"
        return hashlib.sha256(content.encode("utf-8")).hexdigest()
    
    async def is_duplicate(self, source: str, content_hash: str, ttl: int = 86400) -> bool:
        redis_key = f"dedup:{source}"
        
        if redis_key in self._local_cache and content_hash in self._local_cache[redis_key]:
            return True
        
        try:
            redis = await self._get_redis()
            is_member = await redis.sismember(redis_key, content_hash)
            
            if is_member:
                if redis_key not in self._local_cache:
                    self._local_cache[redis_key] = set()
                self._local_cache[redis_key].add(content_hash)
                return True
            
            await redis.sadd(redis_key, content_hash)
            await redis.expire(redis_key, ttl)
            
            if redis_key not in self._local_cache:
                self._local_cache[redis_key] = set()
            self._local_cache[redis_key].add(content_hash)
            return False
        except Exception as e:
            logger.error(f"去重检查失败: {e}")
            if redis_key not in self._local_cache:
                self._local_cache[redis_key] = set()
            if content_hash in self._local_cache[redis_key]:
                return True
            self._local_cache[redis_key].add(content_hash)
            return False


class HtmlParser:
    """HTML解析工具类"""
    
    def __init__(self, html: str, base_url: str = ""):
        self.soup = BeautifulSoup(html, "lxml")
        self.base_url = base_url
    
    def get_text(self, selector: str, default: str = "") -> str:
        element = self.soup.select_one(selector)
        return element.get_text(strip=True) if element else default
    
    def get_texts(self, selector: str) -> List[str]:
        return [e.get_text(strip=True) for e in self.soup.select(selector)]
    
    def get_attr(self, selector: str, attr: str, default: str = "") -> str:
        element = self.soup.select_one(selector)
        return element[attr] if element and element.has_attr(attr) else default
    
    def get_links(self, selector: str = "a") -> List[str]:
        links = []
        for a in self.soup.select(selector):
            if a.has_attr("href") and not a["href"].startswith(("#", "javascript:")):
                links.append(urljoin(self.base_url, a["href"]))
        return links


class TimeParser:
    """时间解析工具类"""
    
    FORMATS = [
        "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d",
        "%Y/%m/%d %H:%M:%S", "%Y/%m/%d %H:%M", "%Y/%m/%d",
        "%Y年%m月%d日 %H:%M", "%Y年%m月%d日",
    ]
    
    @classmethod
    def parse(cls, time_str: str, default: Optional[datetime] = None) -> Optional[datetime]:
        if not time_str:
            return default
        
        time_str = time_str.strip()
        now = datetime.now(timezone.utc)
        
        if "刚刚" in time_str:
            return now
        if "分钟前" in time_str:
            m = re.search(r"(\d+)分钟前", time_str)
            return now - timedelta(minutes=int(m.group(1))) if m else now
        if "小时前" in time_str:
            m = re.search(r"(\d+)小时前", time_str)
            return now - timedelta(hours=int(m.group(1))) if m else now
        
        for fmt in cls.FORMATS:
            try:
                dt = datetime.strptime(time_str, fmt)
                if "%Y" not in fmt:
                    dt = dt.replace(year=now.year)
                dt = dt.replace(tzinfo=timezone(timedelta(hours=8)))
                return dt.astimezone(timezone.utc)
            except ValueError:
                continue
        return default


class StreamProducer:
    """Redis Stream消息队列生产者"""
    
    def __init__(self, redis_client=None):
        self._redis = redis_client
    
    async def _get_redis(self):
        if self._redis is None:
            self._redis = get_redis()
        return self._redis
    
    async def write_news(self, news_data: Dict) -> bool:
        try:
            redis = await self._get_redis()
            data = self._serialize_data(news_data)
            await redis.xadd("stream:news", {"data": json.dumps(data, ensure_ascii=False)}, maxlen=10000)
            logger.info(f"新闻写入队列: {news_data.get('id')}")
            return True
        except Exception as e:
            logger.error(f"写入新闻队列失败: {e}")
            return False
    
    async def write_dm(self, dm_data: Dict) -> bool:
        try:
            redis = await self._get_redis()
            data = self._serialize_data(dm_data)
            await redis.xadd("stream:dm", {"data": json.dumps(data, ensure_ascii=False)}, maxlen=10000)
            logger.info(f"董秘问答写入队列: {dm_data.get('id')}")
            return True
        except Exception as e:
            logger.error(f"写入董秘问答队列失败: {e}")
            return False
    
    def _serialize_data(self, data: Dict) -> Dict:
        result = {}
        for k, v in data.items():
            if isinstance(v, datetime):
                result[k] = v.isoformat()
            else:
                result[k] = v
        return result
