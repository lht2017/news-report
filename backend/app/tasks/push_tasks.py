"""
推送定时任务
早报/午盘/晚报推送
"""
import asyncio
from datetime import datetime, timezone, timedelta
from typing import List, Dict, Any, Optional
from motor.motor_asyncio import AsyncIOMotorDatabase
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from loguru import logger

from app.core.database import get_mongodb, get_postgres_session, get_redis
from app.services.push_service import push_service
from app.models.postgres import PushConfig


class TradingCalendar:
    """A股交易日历"""
    
    def __init__(self):
        self._trading_days: Optional[set] = None
    
    async def load_trading_days(self):
        """加载交易日历"""
        try:
            import csv
            trading_days = set()
            
            with open("data/trading_calendar.csv", "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if row.get("is_trading", "1") == "1":
                        trading_days.add(row["date"])
            
            self._trading_days = trading_days
            logger.info(f"加载交易日历完成，共{len(trading_days)}个交易日")
            
        except FileNotFoundError:
            logger.warning("交易日历文件不存在，默认所有工作日为交易日")
            self._trading_days = None
        except Exception as e:
            logger.error(f"加载交易日历失败: {e}")
            self._trading_days = None
    
    def is_trading_day(self, date: Optional[datetime] = None) -> bool:
        """
        判断是否为交易日
        
        Args:
            date: 日期，默认今天
        """
        if date is None:
            date = datetime.now()
        
        if self._trading_days is not None:
            date_str = date.strftime("%Y-%m-%d")
            return date_str in self._trading_days
        else:
            return date.weekday() < 5


trading_calendar = TradingCalendar()


class ReportGenerator:
    """报告生成器"""
    
    def __init__(self):
        self._db: Optional[AsyncIOMotorDatabase] = None
    
    async def _get_db(self) -> AsyncIOMotorDatabase:
        """获取MongoDB数据库"""
        if self._db is None:
            self._db = get_mongodb()
        return self._db
    
    async def generate_morning_report(
        self,
        start_time: datetime,
        end_time: datetime,
    ) -> Dict[str, Any]:
        """
        生成早报
        
        Args:
            start_time: 开始时间
            end_time: 结束时间
        """
        db = await self._get_db()
        
        news_cursor = db["news"].find({
            "publishTime": {"$gte": start_time, "$lt": end_time},
            "importanceLevel": {"$gte": 4},
        }).sort("importanceLevel", -1).limit(20)
        
        news_list = await news_cursor.to_list(length=20)
        
        tags_count = {}
        for news in news_list:
            for tag in news.get("tags", []):
                tags_count[tag] = tags_count.get(tag, 0) + 1
        
        sorted_tags = sorted(tags_count.items(), key=lambda x: x[1], reverse=True)[:10]
        
        return {
            "news_list": news_list,
            "dm_list": [],
            "time_range": {
                "start": start_time.strftime("%Y-%m-%d %H:%M"),
                "end": end_time.strftime("%Y-%m-%d %H:%M"),
            },
            "hot_tags": [tag for tag, count in sorted_tags],
        }
    
    async def generate_noon_report(
        self,
        start_time: datetime,
        end_time: datetime,
    ) -> Dict[str, Any]:
        """
        生成午盘报告
        
        Args:
            start_time: 开始时间
            end_time: 结束时间
        """
        db = await self._get_db()
        
        news_cursor = db["news"].find({
            "publishTime": {"$gte": start_time, "$lt": end_time},
            "importanceLevel": {"$gte": 3},
        }).sort("publishTime", -1).limit(15)
        
        news_list = await news_cursor.to_list(length=15)
        
        dm_cursor = db["dm_interactions"].find({
            "answerTime": {"$gte": start_time, "$lt": end_time},
            "isHighPriority": True,
        }).sort("answerTime", -1).limit(10)
        
        dm_list = await dm_cursor.to_list(length=10)
        
        return {
            "news_list": news_list,
            "dm_list": dm_list,
            "time_range": {
                "start": start_time.strftime("%Y-%m-%d %H:%M"),
                "end": end_time.strftime("%Y-%m-%d %H:%M"),
            },
        }
    
    async def generate_evening_report(
        self,
        start_time: datetime,
        end_time: datetime,
    ) -> Dict[str, Any]:
        """
        生成晚报
        
        Args:
            start_time: 开始时间
            end_time: 结束时间
        """
        db = await self._get_db()
        
        news_cursor = db["news"].find({
            "publishTime": {"$gte": start_time, "$lt": end_time},
            "importanceLevel": {"$gte": 3},
        }).sort("importanceLevel", -1).limit(20)
        
        news_list = await news_cursor.to_list(length=20)
        
        dm_cursor = db["dm_interactions"].find({
            "answerTime": {"$gte": start_time, "$lt": end_time},
        }).sort("answerTime", -1).limit(15)
        
        dm_list = await dm_cursor.to_list(length=15)
        
        return {
            "news_list": news_list,
            "dm_list": dm_list,
            "time_range": {
                "start": start_time.strftime("%Y-%m-%d %H:%M"),
                "end": end_time.strftime("%Y-%m-%d %H:%M"),
            },
        }


report_generator = ReportGenerator()


async def get_enabled_push_users() -> List[Dict[str, Any]]:
    """获取启用推送的用户列表"""
    users = []
    
    try:
        async for session in get_postgres_session():
            result = await session.execute(
                select(PushConfig).where(PushConfig.enabled == True)
            )
            configs = result.scalars().all()
            
            for config in configs:
                users.append({
                    "user_id": config.user_id,
                    "webhook_url": config.webhook_url,
                    "push_level": config.push_level,
                    "push_time_start": config.push_time_start,
                    "push_time_end": config.push_time_end,
                })
            break
    except Exception as e:
        logger.error(f"获取推送用户列表失败: {e}")
    
    return users


async def morning_report_task():
    """早报推送任务"""
    try:
        if not trading_calendar.is_trading_day():
            logger.info("今日非交易日，跳过早报推送")
            return
        
        logger.info("开始执行早报推送任务")
        
        now = datetime.now()
        start_time = now.replace(hour=20, minute=0, second=0, microsecond=0) - timedelta(days=1)
        end_time = now.replace(hour=8, minute=0, second=0, microsecond=0)
        
        report = await report_generator.generate_morning_report(start_time, end_time)
        
        if not report["news_list"]:
            logger.info("早报内容为空，跳过推送")
            return
        
        users = await get_enabled_push_users()
        
        for user in users:
            if not user.get("webhook_url"):
                continue
            
            try:
                await push_service.push_daily_report(
                    webhook_url=user["webhook_url"],
                    report_type="morning",
                    news_list=report["news_list"],
                    dm_list=report["dm_list"],
                    time_range=report["time_range"],
                )
                logger.info(f"早报推送成功: 用户={user['user_id']}")
            except Exception as e:
                logger.error(f"早报推送失败: 用户={user['user_id']}, 错误={e}")
        
        logger.info(f"早报推送任务完成，共推送{len(users)}个用户")
        
    except Exception as e:
        logger.error(f"早报推送任务异常: {e}")


async def noon_report_task():
    """午盘推送任务"""
    try:
        if not trading_calendar.is_trading_day():
            logger.info("今日非交易日，跳过午盘推送")
            return
        
        logger.info("开始执行午盘推送任务")
        
        now = datetime.now()
        start_time = now.replace(hour=9, minute=0, second=0, microsecond=0)
        end_time = now.replace(hour=11, minute=30, second=0, microsecond=0)
        
        report = await report_generator.generate_noon_report(start_time, end_time)
        
        if not report["news_list"] and not report["dm_list"]:
            logger.info("午盘内容为空，跳过推送")
            return
        
        users = await get_enabled_push_users()
        
        for user in users:
            if not user.get("webhook_url"):
                continue
            
            try:
                await push_service.push_daily_report(
                    webhook_url=user["webhook_url"],
                    report_type="noon",
                    news_list=report["news_list"],
                    dm_list=report["dm_list"],
                    time_range=report["time_range"],
                )
                logger.info(f"午盘推送成功: 用户={user['user_id']}")
            except Exception as e:
                logger.error(f"午盘推送失败: 用户={user['user_id']}, 错误={e}")
        
        logger.info(f"午盘推送任务完成，共推送{len(users)}个用户")
        
    except Exception as e:
        logger.error(f"午盘推送任务异常: {e}")


async def evening_report_task():
    """晚报推送任务"""
    try:
        if not trading_calendar.is_trading_day():
            logger.info("今日非交易日，跳过晚报推送")
            return
        
        logger.info("开始执行晚报推送任务")
        
        now = datetime.now()
        start_time = now.replace(hour=9, minute=0, second=0, microsecond=0)
        end_time = now.replace(hour=17, minute=0, second=0, microsecond=0)
        
        report = await report_generator.generate_evening_report(start_time, end_time)
        
        if not report["news_list"] and not report["dm_list"]:
            logger.info("晚报内容为空，跳过推送")
            return
        
        users = await get_enabled_push_users()
        
        for user in users:
            if not user.get("webhook_url"):
                continue
            
            try:
                await push_service.push_daily_report(
                    webhook_url=user["webhook_url"],
                    report_type="evening",
                    news_list=report["news_list"],
                    dm_list=report["dm_list"],
                    time_range=report["time_range"],
                )
                logger.info(f"晚报推送成功: 用户={user['user_id']}")
            except Exception as e:
                logger.error(f"晚报推送失败: 用户={user['user_id']}, 错误={e}")
        
        logger.info(f"晚报推送任务完成，共推送{len(users)}个用户")
        
    except Exception as e:
        logger.error(f"晚报推送任务异常: {e}")
