"""
定时任务调度器
使用APScheduler实现异步任务调度
"""
import asyncio
from typing import Optional
from datetime import datetime, timezone, timedelta
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger
from apscheduler.jobstores.memory import MemoryJobStore
from apscheduler.executors.pool import ThreadPoolExecutor
from loguru import logger

from app.core.config import settings


class TaskScheduler:
    """定时任务调度器"""
    
    def __init__(self):
        self.scheduler: Optional[AsyncIOScheduler] = None
        self._running = False
    
    def init_scheduler(self):
        """初始化调度器"""
        jobstores = {
            "default": MemoryJobStore(),
        }
        
        executors = {
            "default": ThreadPoolExecutor(20),
        }
        
        job_defaults = {
            "coalesce": True,
            "max_instances": 3,
            "misfire_grace_time": 60,
        }
        
        self.scheduler = AsyncIOScheduler(
            jobstores=jobstores,
            executors=executors,
            job_defaults=job_defaults,
            timezone="Asia/Shanghai",
        )
        
        logger.info("定时任务调度器初始化完成")
    
    def start(self):
        """启动调度器"""
        if self.scheduler and not self._running:
            self.scheduler.start()
            self._running = True
            logger.info("定时任务调度器已启动")
    
    def stop(self):
        """停止调度器"""
        if self.scheduler and self._running:
            self.scheduler.shutdown(wait=True)
            self._running = False
            logger.info("定时任务调度器已停止")
    
    def add_job(self, func, trigger, job_id: str, **kwargs):
        """
        添加定时任务
        
        Args:
            func: 任务函数
            trigger: 触发器
            job_id: 任务ID
            **kwargs: 其他参数
        """
        if self.scheduler:
            self.scheduler.add_job(func, trigger, id=job_id, **kwargs)
            logger.info(f"添加定时任务: {job_id}")
    
    def remove_job(self, job_id: str):
        """
        移除定时任务
        
        Args:
            job_id: 任务ID
        """
        if self.scheduler:
            self.scheduler.remove_job(job_id)
            logger.info(f"移除定时任务: {job_id}")
    
    def pause_job(self, job_id: str):
        """
        暂停定时任务
        
        Args:
            job_id: 任务ID
        """
        if self.scheduler:
            self.scheduler.pause_job(job_id)
            logger.info(f"暂停定时任务: {job_id}")
    
    def resume_job(self, job_id: str):
        """
        恢复定时任务
        
        Args:
            job_id: 任务ID
        """
        if self.scheduler:
            self.scheduler.resume_job(job_id)
            logger.info(f"恢复定时任务: {job_id}")
    
    def get_jobs(self):
        """获取所有任务"""
        if self.scheduler:
            return self.scheduler.get_jobs()
        return []
    
    def get_job(self, job_id: str):
        """
        获取指定任务
        
        Args:
            job_id: 任务ID
        """
        if self.scheduler:
            return self.scheduler.get_job(job_id)
        return None
    
    def setup_default_jobs(self):
        """设置默认定时任务"""
        from app.tasks.crawler_tasks import crawler_scheduler_task
        from app.tasks.push_tasks import (
            morning_report_task,
            noon_report_task,
            evening_report_task,
        )
        from app.tasks.cleanup_tasks import (
            cache_cleanup_task,
            log_cleanup_task,
        )
        
        self.add_job(
            crawler_scheduler_task,
            IntervalTrigger(minutes=1),
            job_id="crawler_scheduler",
            name="爬虫调度任务",
            replace_existing=True,
        )
        
        self.add_job(
            morning_report_task,
            CronTrigger(hour=8, minute=30, day_of_week="mon-fri"),
            job_id="morning_report",
            name="早报推送任务",
            replace_existing=True,
        )
        
        self.add_job(
            noon_report_task,
            CronTrigger(hour=11, minute=30, day_of_week="mon-fri"),
            job_id="noon_report",
            name="午盘推送任务",
            replace_existing=True,
        )
        
        self.add_job(
            evening_report_task,
            CronTrigger(hour=17, minute=30, day_of_week="mon-fri"),
            job_id="evening_report",
            name="晚报推送任务",
            replace_existing=True,
        )
        
        self.add_job(
            cache_cleanup_task,
            IntervalTrigger(hours=1),
            job_id="cache_cleanup",
            name="缓存清理任务",
            replace_existing=True,
        )
        
        self.add_job(
            log_cleanup_task,
            CronTrigger(hour=3, minute=0),
            job_id="log_cleanup",
            name="日志清理任务",
            replace_existing=True,
        )
        
        logger.info("默认定时任务设置完成")


task_scheduler = TaskScheduler()
