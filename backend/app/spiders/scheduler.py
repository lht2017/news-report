"""
爬虫调度器
支持多平台并行抓取、频率控制、健康检查
"""
import asyncio
from datetime import datetime, timezone
from typing import Dict, List, Optional, Type
from loguru import logger

from app.spiders.adapter import SpiderAdapter
from app.spiders.utils import StreamProducer


class SpiderScheduler:
    """
    爬虫调度器
    
    功能:
    1. 支持配置不同平台的抓取频率
    2. 支持多平台并行抓取
    3. 支持健康检查和自动重试
    4. 抓取状态记录
    """
    
    def __init__(self):
        self.spiders: Dict[str, SpiderAdapter] = {}
        self.stream = StreamProducer()
        self._running = False
        self._tasks: List[asyncio.Task] = []
        
        # 抓取频率配置 (秒)
        self.frequency_config = {
            "EASTMONEY": 60,        # 东方财富: 1分钟
            "THS": 60,              # 同花顺: 1分钟
            "YICAI": 300,           # 第一财经: 5分钟
            "REUTERS": 300,         # 路透社: 5分钟
            "SZSE_DM": 300,         # 深交所互动易: 5分钟
            "SSE_DM": 300,          # 上交所e互动: 5分钟
        }
        
        # 失败计数
        self.failure_counts: Dict[str, int] = {}
        self.max_failures = 3
    
    def register_spider(self, spider: SpiderAdapter) -> None:
        """注册爬虫"""
        source = spider.source
        self.spiders[source] = spider
        self.failure_counts[source] = 0
        logger.info(f"注册爬虫: {source}")
    
    def unregister_spider(self, source: str) -> None:
        """注销爬虫"""
        if source in self.spiders:
            del self.spiders[source]
            del self.failure_counts[source]
            logger.info(f"注销爬虫: {source}")
    
    async def run_spider(self, source: str, limit: int = 20) -> Dict:
        """
        运行单个爬虫
        
        Args:
            source: 爬虫来源标识
            limit: 抓取数量限制
            
        Returns:
            抓取结果统计
        """
        spider = self.spiders.get(source)
        if not spider:
            logger.error(f"爬虫不存在: {source}")
            return {"source": source, "success": False, "error": "Spider not found"}
        
        result = {
            "source": source,
            "data_type": spider.get_data_type(),
            "total": 0,
            "success": 0,
            "failed": 0,
            "duplicates": 0,
            "errors": [],
        }
        
        try:
            # 健康检查
            if not await spider.check_health():
                logger.warning(f"爬虫健康检查失败: {source}")
                result["errors"].append("Health check failed")
                self._record_failure(source)
                return result
            
            # 抓取数据
            raw_data_list = await spider.fetch_latest_data(limit=limit)
            result["total"] = len(raw_data_list)
            
            # 解析并写入队列
            for raw_data in raw_data_list:
                try:
                    parsed_data = await spider.parse_data(raw_data)
                    
                    if parsed_data is None:
                        result["duplicates"] += 1
                        continue
                    
                    # 写入消息队列
                    if spider.get_data_type() == "news":
                        success = await self.stream.write_news(parsed_data)
                    else:
                        success = await self.stream.write_dm(parsed_data)
                    
                    if success:
                        result["success"] += 1
                    else:
                        result["failed"] += 1
                        
                except Exception as e:
                    result["failed"] += 1
                    result["errors"].append(str(e))
                    logger.error(f"解析数据失败 [{source}]: {e}")
            
            # 重置失败计数
            self.failure_counts[source] = 0
            
        except Exception as e:
            logger.error(f"爬虫运行失败 [{source}]: {e}")
            result["errors"].append(str(e))
            self._record_failure(source)
        
        return result
    
    async def run_all_spiders(self, limit: int = 20) -> List[Dict]:
        """
        并行运行所有爬虫
        
        Args:
            limit: 每个爬虫抓取数量限制
            
        Returns:
            所有爬虫的抓取结果
        """
        tasks = []
        for source in self.spiders:
            task = asyncio.create_task(self.run_spider(source, limit))
            tasks.append(task)
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        return [r for r in results if not isinstance(r, Exception)]
    
    async def start_scheduler(self) -> None:
        """
        启动定时调度器
        
        每个爬虫按照配置的频率独立运行
        """
        self._running = True
        logger.info("爬虫调度器启动")
        
        # 为每个爬虫创建独立的定时任务
        for source, spider in self.spiders.items():
            frequency = self.frequency_config.get(source, 300)
            task = asyncio.create_task(self._run_periodic(source, frequency))
            self._tasks.append(task)
        
        # 等待所有任务
        await asyncio.gather(*self._tasks, return_exceptions=True)
    
    async def stop_scheduler(self) -> None:
        """停止调度器"""
        self._running = False
        
        # 取消所有任务
        for task in self._tasks:
            task.cancel()
        
        # 关闭所有爬虫
        for spider in self.spiders.values():
            if hasattr(spider, 'close'):
                await spider.close()
        
        logger.info("爬虫调度器停止")
    
    async def _run_periodic(self, source: str, interval: int) -> None:
        """
        定期运行爬虫
        
        Args:
            source: 爬虫来源标识
            interval: 运行间隔(秒)
        """
        while self._running:
            try:
                logger.info(f"开始抓取: {source}")
                result = await self.run_spider(source)
                logger.info(f"抓取完成 [{source}]: 成功{result['success']}, 重复{result['duplicates']}, 失败{result['failed']}")
                
                # 检查是否连续失败
                if self.failure_counts.get(source, 0) >= self.max_failures:
                    logger.warning(f"爬虫连续失败{self.max_failures}次，触发告警: {source}")
                    # TODO: 发送告警通知
                
            except Exception as e:
                logger.error(f"定时任务执行失败 [{source}]: {e}")
            
            await asyncio.sleep(interval)
    
    def _record_failure(self, source: str) -> None:
        """记录失败次数"""
        self.failure_counts[source] = self.failure_counts.get(source, 0) + 1
    
    def get_status(self) -> Dict:
        """获取调度器状态"""
        return {
            "running": self._running,
            "spiders": list(self.spiders.keys()),
            "failure_counts": self.failure_counts,
            "frequency_config": self.frequency_config,
        }


# 全局调度器实例
scheduler = SpiderScheduler()
