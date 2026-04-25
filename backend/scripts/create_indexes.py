"""
创建数据库索引脚本
优化查询性能
"""
import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy import text
from motor.motor_asyncio import AsyncIOMotorClient
from loguru import logger


async def create_mongodb_indexes():
    """创建 MongoDB 索引"""
    try:
        client = AsyncIOMotorClient("mongodb://localhost:27017")
        db = client["news_report"]
        
        logger.info("开始创建 MongoDB 索引...")
        
        news_collection = db["news"]
        await news_collection.create_index([("id", 1)], unique=True)
        await news_collection.create_index([("source", 1)])
        await news_collection.create_index([("publishTime", -1)])
        await news_collection.create_index([("importanceLevel", -1)])
        await news_collection.create_index([("tags", 1)])
        await news_collection.create_index([("isFlash", 1)])
        await news_collection.create_index([("title", "text"), ("content", "text")])
        await news_collection.create_index([("relatedStocks.code", 1)])
        logger.info("News 集合索引创建完成")
        
        dm_collection = db["dm_interactions"]
        await dm_collection.create_index([("id", 1)], unique=True)
        await dm_collection.create_index([("stock.code", 1)])
        await dm_collection.create_index([("stock.name", 1)])
        await dm_collection.create_index([("stock.market", 1)])
        await dm_collection.create_index([("answerTime", -1)])
        await dm_collection.create_index([("questionTime", -1)])
        await dm_collection.create_index([("isHighPriority", -1)])
        await dm_collection.create_index([("sensitiveTags", 1)])
        await dm_collection.create_index([("question", "text"), ("answer", "text")])
        logger.info("DM Interactions 集合索引创建完成")
        
        client.close()
        logger.info("MongoDB 索引创建完成")
        
    except Exception as e:
        logger.error(f"创建 MongoDB 索引失败: {e}")


async def create_postgresql_indexes():
    """创建 PostgreSQL 索引"""
    try:
        engine = create_async_engine("postgresql+asyncpg://postgres:postgres@localhost:5432/news_report")
        
        async with engine.begin() as conn:
            logger.info("开始创建 PostgreSQL 索引...")
            
            await conn.execute(text("CREATE INDEX IF NOT EXISTS idx_stocks_code ON stocks(code)"))
            await conn.execute(text("CREATE INDEX IF NOT EXISTS idx_stocks_market ON stocks(market)"))
            await conn.execute(text("CREATE INDEX IF NOT EXISTS idx_stocks_industry ON stocks(industry)"))
            logger.info("Stocks 表索引创建完成")
            
            await conn.execute(text("CREATE INDEX IF NOT EXISTS idx_subscribes_user_id ON subscribes(user_id)"))
            await conn.execute(text("CREATE INDEX IF NOT EXISTS idx_subscribes_type ON subscribes(type)"))
            await conn.execute(text("CREATE INDEX IF NOT EXISTS idx_subscribes_target_id ON subscribes(target_id)"))
            await conn.execute(text("CREATE INDEX IF NOT EXISTS idx_subscribes_user_type ON subscribes(user_id, type)"))
            logger.info("Subscribes 表索引创建完成")
            
            await conn.execute(text("CREATE INDEX IF NOT EXISTS idx_users_id ON users(id)"))
            await conn.execute(text("CREATE INDEX IF NOT EXISTS idx_users_email ON users(email)"))
            await conn.execute(text("CREATE INDEX IF NOT EXISTS idx_users_phone ON users(phone)"))
            logger.info("Users 表索引创建完成")
            
            await conn.execute(text("CREATE INDEX IF NOT EXISTS idx_push_configs_user_id ON push_configs(user_id)"))
            logger.info("Push Configs 表索引创建完成")
            
            await conn.execute(text("CREATE INDEX IF NOT EXISTS idx_collections_user_id ON collections(user_id)"))
            await conn.execute(text("CREATE INDEX IF NOT EXISTS idx_collections_type ON collections(type)"))
            await conn.execute(text("CREATE INDEX IF NOT EXISTS idx_collections_target_id ON collections(target_id)"))
            logger.info("Collections 表索引创建完成")
            
        await engine.dispose()
        logger.info("PostgreSQL 索引创建完成")
        
    except Exception as e:
        logger.error(f"创建 PostgreSQL 索引失败: {e}")


async def main():
    """主函数"""
    logger.info("开始创建数据库索引...")
    
    await create_postgresql_indexes()
    await create_mongodb_indexes()
    
    logger.info("所有数据库索引创建完成")


if __name__ == "__main__":
    asyncio.run(main())
