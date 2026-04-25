"""
爬虫启动入口
支持单独启动某个平台爬虫，或启动调度器
"""
import asyncio
import argparse
import sys
from typing import Optional

from loguru import logger

from app.spiders.scheduler import scheduler
from app.spiders.adapters.eastmoney import EastMoneyNewsSpider, EastMoneyDmSpider


async def run_single_spider(source: str, limit: int = 20) -> None:
    """
    运行单个爬虫
    
    Args:
        source: 爬虫来源标识
        limit: 抓取数量限制
    """
    # 注册爬虫
    spider = _get_spider(source)
    if not spider:
        logger.error(f"未找到爬虫: {source}")
        return
    
    scheduler.register_spider(spider)
    
    try:
        result = await scheduler.run_spider(source, limit)
        
        print(f"\n抓取结果:")
        print(f"  来源: {result['source']}")
        print(f"  数据类型: {result['data_type']}")
        print(f"  总数: {result['total']}")
        print(f"  成功: {result['success']}")
        print(f"  重复: {result['duplicates']}")
        print(f"  失败: {result['failed']}")
        
        if result['errors']:
            print(f"\n错误信息:")
            for error in result['errors'][:5]:
                print(f"  - {error}")
                
    finally:
        if hasattr(spider, 'close'):
            await spider.close()


async def run_scheduler() -> None:
    """启动调度器"""
    # 注册所有爬虫
    _register_all_spiders()
    
    try:
        await scheduler.start_scheduler()
    except KeyboardInterrupt:
        logger.info("收到中断信号，停止调度器")
        await scheduler.stop_scheduler()


async def health_check(source: Optional[str] = None) -> None:
    """
    健康检查
    
    Args:
        source: 指定爬虫来源，为空则检查所有
    """
    if source:
        spider = _get_spider(source)
        if not spider:
            print(f"未找到爬虫: {source}")
            return
        
        healthy = await spider.check_health()
        status = "正常" if healthy else "异常"
        print(f"{source}: {status}")
        
        if hasattr(spider, 'close'):
            await spider.close()
    else:
        _register_all_spiders()
        
        print("\n爬虫健康检查:")
        for src, spider in scheduler.spiders.items():
            healthy = await spider.check_health()
            status = "✓ 正常" if healthy else "✗ 异常"
            print(f"  {src}: {status}")
        
        await scheduler.stop_scheduler()


def _get_spider(source: str):
    """根据来源获取爬虫实例"""
    spiders = {
        "EASTMONEY": EastMoneyNewsSpider,
        "EASTMONEY_DM": EastMoneyDmSpider,
    }
    
    spider_class = spiders.get(source)
    return spider_class() if spider_class else None


def _register_all_spiders():
    """注册所有爬虫"""
    spiders = [
        EastMoneyNewsSpider(),
        EastMoneyDmSpider(),
    ]
    
    for spider in spiders:
        scheduler.register_spider(spider)


def main():
    """主入口"""
    parser = argparse.ArgumentParser(description="财经快讯爬虫")
    parser.add_argument(
        "command",
        choices=["run", "schedule", "health"],
        help="运行命令: run(单次运行), schedule(启动调度器), health(健康检查)",
    )
    parser.add_argument(
        "--source",
        "-s",
        help="指定爬虫来源",
    )
    parser.add_argument(
        "--limit",
        "-l",
        type=int,
        default=20,
        help="抓取数量限制 (默认: 20)",
    )
    
    args = parser.parse_args()
    
    # 配置日志
    logger.remove()
    logger.add(
        sys.stderr,
        level="INFO",
        format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | {message}",
    )
    
    if args.command == "run":
        if not args.source:
            print("错误: 单次运行需要指定 --source 参数")
            sys.exit(1)
        asyncio.run(run_single_spider(args.source, args.limit))
    
    elif args.command == "schedule":
        print("启动爬虫调度器... (Ctrl+C 停止)")
        asyncio.run(run_scheduler())
    
    elif args.command == "health":
        asyncio.run(health_check(args.source))


if __name__ == "__main__":
    main()
