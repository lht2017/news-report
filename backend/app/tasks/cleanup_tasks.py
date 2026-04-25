"""
清理任务
缓存清理、日志清理
"""
import os
import glob
from datetime import datetime, timedelta
from typing import Optional
from loguru import logger

from app.core.database import get_redis


async def cache_cleanup_task():
    """缓存清理任务"""
    try:
        logger.info("开始执行缓存清理任务")
        
        redis = get_redis()
        
        pattern_keys = [
            "cache:news:*",
            "cache:dm:*",
            "cache:flash_news",
            "cache:hot_news",
            "cache:hot_dm",
        ]
        
        total_deleted = 0
        
        for pattern in pattern_keys:
            keys = await redis.keys(pattern)
            if keys:
                deleted = await redis.delete(*keys)
                total_deleted += deleted
                logger.debug(f"清理缓存: {pattern}, 删除{deleted}个键")
        
        logger.info(f"缓存清理任务完成，共删除{total_deleted}个缓存键")
        
    except Exception as e:
        logger.error(f"缓存清理任务异常: {e}")


async def log_cleanup_task():
    """日志清理任务"""
    try:
        logger.info("开始执行日志清理任务")
        
        log_dir = "logs"
        if not os.path.exists(log_dir):
            logger.info("日志目录不存在，跳过清理")
            return
        
        retention_days = 30
        cutoff_date = datetime.now() - timedelta(days=retention_days)
        
        log_files = glob.glob(os.path.join(log_dir, "*.log*"))
        
        deleted_count = 0
        for log_file in log_files:
            try:
                file_mtime = datetime.fromtimestamp(os.path.getmtime(log_file))
                if file_mtime < cutoff_date:
                    os.remove(log_file)
                    deleted_count += 1
                    logger.debug(f"删除过期日志: {log_file}")
            except Exception as e:
                logger.warning(f"删除日志文件失败: {log_file}, 错误: {e}")
        
        logger.info(f"日志清理任务完成，共删除{deleted_count}个过期日志文件")
        
    except Exception as e:
        logger.error(f"日志清理任务异常: {e}")


async def temp_file_cleanup_task():
    """临时文件清理任务"""
    try:
        logger.info("开始执行临时文件清理任务")
        
        temp_dirs = ["temp", "tmp"]
        deleted_count = 0
        
        for temp_dir in temp_dirs:
            if not os.path.exists(temp_dir):
                continue
            
            cutoff_date = datetime.now() - timedelta(hours=24)
            
            for root, dirs, files in os.walk(temp_dir):
                for file in files:
                    try:
                        file_path = os.path.join(root, file)
                        file_mtime = datetime.fromtimestamp(os.path.getmtime(file_path))
                        if file_mtime < cutoff_date:
                            os.remove(file_path)
                            deleted_count += 1
                    except Exception as e:
                        logger.warning(f"删除临时文件失败: {file_path}, 错误: {e}")
        
        logger.info(f"临时文件清理任务完成，共删除{deleted_count}个文件")
        
    except Exception as e:
        logger.error(f"临时文件清理任务异常: {e}")
