"""
Redis Stream 消息消费者基类
"""
import asyncio
import json
from abc import ABC, abstractmethod
from typing import List, Dict, Optional, Callable
from datetime import datetime, timezone
from loguru import logger

from app.core.database import get_redis


class BaseConsumer(ABC):
    """
    消费者基类
    
    功能:
    1. 异步消费Redis Stream
    2. 手动ACK确认
    3. 批量消费
    4. 错误处理和重试
    """
    
    def __init__(
        self,
        stream_key: str,
        consumer_group: str,
        consumer_name: str,
        batch_size: int = 10,
        max_retries: int = 3,
    ):
        self.stream_key = stream_key
        self.consumer_group = consumer_group
        self.consumer_name = consumer_name
        self.batch_size = batch_size
        self.max_retries = max_retries
        
        self._redis = None
        self._running = False
        self._retry_counts: Dict[str, int] = {}
    
    async def _get_redis(self):
        """获取Redis客户端"""
        if self._redis is None:
            self._redis = get_redis()
        return self._redis
    
    async def ensure_group(self) -> None:
        """确保消费者组存在"""
        redis = await self._get_redis()
        
        try:
            await redis.xgroup_create(
                self.stream_key,
                self.consumer_group,
                id="0",
                mkstream=True,
            )
            logger.info(f"创建消费者组: {self.consumer_group}")
        except Exception as e:
            if "BUSYGROUP" in str(e):
                logger.debug(f"消费者组已存在: {self.consumer_group}")
            else:
                raise
    
    async def consume(self) -> List[Dict]:
        """
        消费消息
        
        Returns:
            消息列表
        """
        redis = await self._get_redis()
        
        # 读取消息
        messages = await redis.xreadgroup(
            groupname=self.consumer_group,
            consumername=self.consumer_name,
            streams={self.stream_key: ">"},
            count=self.batch_size,
            block=1000,  # 阻塞1秒
        )
        
        if not messages:
            return []
        
        result = []
        for stream_key, entries in messages:
            for message_id, message_data in entries:
                try:
                    # 解析消息
                    data_str = message_data.get("data", "{}")
                    data = json.loads(data_str)
                    data["_message_id"] = message_id
                    result.append(data)
                except json.JSONDecodeError as e:
                    logger.error(f"消息解析失败: {e}")
                    # ACK无效消息
                    await redis.xack(self.stream_key, self.consumer_group, message_id)
        
        return result
    
    async def ack(self, message_id: str) -> None:
        """
        确认消息
        
        Args:
            message_id: 消息ID
        """
        redis = await self._get_redis()
        await redis.xack(self.stream_key, self.consumer_group, message_id)
    
    async def process_with_retry(self, message: Dict) -> bool:
        """
        带重试的消息处理
        
        Args:
            message: 消息数据
            
        Returns:
            是否处理成功
        """
        message_id = message.get("_message_id", "")
        
        for attempt in range(self.max_retries):
            try:
                result = await self.process(message)
                if result:
                    await self.ack(message_id)
                    # 清除重试计数
                    if message_id in self._retry_counts:
                        del self._retry_counts[message_id]
                    return True
                else:
                    logger.warning(f"消息处理返回失败: {message_id}")
            except Exception as e:
                logger.error(f"消息处理失败 (尝试 {attempt + 1}/{self.max_retries}): {e}")
                
                # 记录重试次数
                self._retry_counts[message_id] = self._retry_counts.get(message_id, 0) + 1
                
                if attempt < self.max_retries - 1:
                    await asyncio.sleep(1)  # 等待1秒后重试
                else:
                    logger.error(f"消息处理失败，已达最大重试次数: {message_id}")
                    # ACK并丢弃消息，避免死循环
                    await self.ack(message_id)
                    if message_id in self._retry_counts:
                        del self._retry_counts[message_id]
                    return False
        
        return False
    
    @abstractmethod
    async def process(self, message: Dict) -> bool:
        """
        处理消息 (子类实现)
        
        Args:
            message: 消息数据
            
        Returns:
            是否处理成功
        """
        pass
    
    async def run(self) -> None:
        """运行消费者"""
        await self.ensure_group()
        self._running = True
        
        logger.info(f"消费者启动: {self.consumer_name} -> {self.stream_key}")
        
        while self._running:
            try:
                messages = await self.consume()
                
                for message in messages:
                    await self.process_with_retry(message)
                    
            except Exception as e:
                logger.error(f"消费者运行错误: {e}")
                await asyncio.sleep(1)
    
    def stop(self) -> None:
        """停止消费者"""
        self._running = False
        logger.info(f"消费者停止: {self.consumer_name}")
    
    def get_status(self) -> Dict:
        """获取消费者状态"""
        return {
            "stream_key": self.stream_key,
            "consumer_group": self.consumer_group,
            "consumer_name": self.consumer_name,
            "running": self._running,
            "retry_counts": len(self._retry_counts),
        }
