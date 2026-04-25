"""
消费者启动入口
支持启动单个消费者或所有消费者
"""
import asyncio
import argparse
import signal
import sys
from typing import List
from loguru import logger

from app.services.news_consumer import NewsConsumer, run_news_consumer
from app.services.dm_consumer import DmConsumer, run_dm_consumer


# 配置日志
logger.remove()
logger.add(
    sys.stderr,
    level="INFO",
    format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan> | {message}",
)


# 全局消费者列表
consumers: List = []
shutdown_event = asyncio.Event()


def signal_handler(sig, frame):
    """信号处理"""
    logger.info("收到停止信号...")
    shutdown_event.set()
    
    # 停止所有消费者
    for consumer in consumers:
        if hasattr(consumer, 'stop'):
            consumer.stop()


async def run_all_consumers():
    """运行所有消费者"""
    global consumers
    
    # 创建消费者
    news_consumer = NewsConsumer(batch_size=20)
    dm_consumer = DmConsumer(batch_size=20)
    
    consumers = [news_consumer, dm_consumer]
    
    # 注册信号处理
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # 并行运行
    tasks = [
        asyncio.create_task(news_consumer.run()),
        asyncio.create_task(dm_consumer.run()),
    ]
    
    # 等待停止信号
    await shutdown_event.wait()
    
    # 取消任务
    for task in tasks:
        task.cancel()
    
    # 等待任务完成
    await asyncio.gather(*tasks, return_exceptions=True)
    
    logger.info("所有消费者已停止")


async def run_single_consumer(consumer_type: str):
    """运行单个消费者"""
    global consumers
    
    if consumer_type == "news":
        consumer = NewsConsumer(batch_size=20)
    elif consumer_type == "dm":
        consumer = DmConsumer(batch_size=20)
    else:
        logger.error(f"未知消费者类型: {consumer_type}")
        return
    
    consumers = [consumer]
    
    # 注册信号处理
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # 运行消费者
    task = asyncio.create_task(consumer.run())
    
    # 等待停止信号
    await shutdown_event.wait()
    
    # 取消任务
    task.cancel()
    
    try:
        await task
    except asyncio.CancelledError:
        pass
    
    logger.info(f"消费者 {consumer_type} 已停止")


def main():
    """主入口"""
    parser = argparse.ArgumentParser(description="消息消费者")
    parser.add_argument(
        "command",
        choices=["all", "news", "dm"],
        help="运行命令: all(所有消费者), news(新闻消费者), dm(董秘问答消费者)",
    )
    
    args = parser.parse_args()
    
    logger.info(f"启动消费者: {args.command}")
    
    if args.command == "all":
        asyncio.run(run_all_consumers())
    else:
        asyncio.run(run_single_consumer(args.command))


if __name__ == "__main__":
    main()
