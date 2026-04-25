"""
爬虫调度任务
"""
import asyncio
from datetime import datetime, timezone, timedelta
from typing import Dict, Any, Optional
from loguru import logger

from app.core.database import get_redis


class CrawlerScheduler:
    """爬虫调度器"""
    
    def __init__(self):
        self._redis = None
        self.platform_configs = {
            "eastmoney": {
                "interval_minutes": 5,
                "last_run_key": "crawler:last_run:eastmoney",
            },
            "ths": {
                "interval_minutes": 10,
                "last_run_key": "crawler:last_run:ths",
            },
            "yicai": {
                "interval_minutes": 15,
                "last_run_key": "crawler:last_run:yicai",
            },
        }
    
    async def _get_redis(self):
        """获取Redis客户端"""
        if self._redis is None:
            self._redis = get_redis()
        return self._redis
    
    async def check_and_run_crawlers(self):
        """检查并运行需要执行的爬虫"""
        redis = await self._get_redis()
        now = datetime.now(timezone.utc)
        
        for platform, config in self.platform_configs.items():
            try:
                last_run_str = await redis.get(config["last_run_key"])
                
                should_run = False
                if last_run_str:
                    last_run = datetime.fromisoformat(last_run_str)
                    elapsed = (now - last_run).total_seconds() / 60
                    if elapsed >= config["interval_minutes"]:
                        should_run = True
                else:
                    should_run = True
                
                if should_run:
                    await self.run_crawler(platform)
                    await redis.set(
                        config["last_run_key"],
                        now.isoformat(),
                        ex=86400,
                    )
                    
            except Exception as e:
                logger.error(f"检查爬虫调度失败 [{platform}]: {e}")
    
    async def run_crawler(self, platform: str):
        """
        运行指定平台的爬虫
        
        Args:
            platform: 平台名称
        """
        logger.info(f"开始运行爬虫: {platform}")
        
        try:
            if platform == "eastmoney":
                await self._run_eastmoney_crawler()
            elif platform == "ths":
                await self._run_ths_crawler()
            elif platform == "yicai":
                await self._run_yicai_crawler()
            else:
                logger.warning(f"未知平台: {platform}")
                
        except Exception as e:
            logger.error(f"运行爬虫失败 [{platform}]: {e}")
    
    async def _run_eastmoney_crawler(self):
        """运行东方财富爬虫"""
        try:
            from app.spiders.adapters.eastmoney import EastMoneyNewsSpider, EastMoneyDmSpider
            
            news_spider = EastMoneyNewsSpider()
            dm_spider = EastMoneyDmSpider()
            
            news_task = asyncio.create_task(news_spider.run())
            dm_task = asyncio.create_task(dm_spider.run())
            
            await asyncio.gather(news_task, dm_task, return_exceptions=True)
            
            logger.info("东方财富爬虫运行完成")
            
        except Exception as e:
            logger.error(f"东方财富爬虫运行异常: {e}")
    
    async def _run_ths_crawler(self):
        """运行同花顺爬虫"""
        logger.info("同花顺爬虫运行（待实现）")
    
    async def _run_yicai_crawler(self):
        """运行第一财经爬虫"""
        logger.info("第一财经爬虫运行（待实现）")


crawler_scheduler = CrawlerScheduler()


async def crawler_scheduler_task():
    """爬虫调度任务入口"""
    try:
        await crawler_scheduler.check_and_run_crawlers()
    except Exception as e:
        logger.error(f"爬虫调度任务异常: {e}")
