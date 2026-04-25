"""
数据库连接模块
包含 PostgreSQL、MongoDB、Redis 的异步连接配置
"""
from typing import AsyncGenerator, Optional
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    create_async_engine,
    async_sessionmaker,
    AsyncEngine,
)
from sqlalchemy.orm import declarative_base
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
import redis.asyncio as redis
from loguru import logger

from app.core.config import settings


# ============================================
# PostgreSQL 配置
# ============================================

Base = declarative_base()

engine: Optional[AsyncEngine] = None
AsyncSessionLocal: Optional[async_sessionmaker[AsyncSession]] = None


def init_postgres() -> None:
    """初始化 PostgreSQL 连接"""
    global engine, AsyncSessionLocal
    
    engine = create_async_engine(
        settings.DATABASE_URL,
        echo=settings.DEBUG,
        pool_pre_ping=True,
        pool_size=10,
        max_overflow=20,
        pool_recycle=3600,
    )
    
    AsyncSessionLocal = async_sessionmaker(
        engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autocommit=False,
        autoflush=False,
    )
    
    logger.info(f"PostgreSQL 连接初始化: {settings.POSTGRES_HOST}:{settings.POSTGRES_PORT}")


async def get_postgres_session() -> AsyncGenerator[AsyncSession, None]:
    """获取 PostgreSQL 会话 (依赖注入)"""
    if AsyncSessionLocal is None:
        raise RuntimeError("PostgreSQL 未初始化，请先调用 init_postgres()")
    
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def init_postgres_tables() -> None:
    """创建 PostgreSQL 表"""
    if engine is None:
        raise RuntimeError("PostgreSQL 未初始化")
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    logger.info("PostgreSQL 表创建完成")


async def close_postgres() -> None:
    """关闭 PostgreSQL 连接"""
    global engine
    if engine:
        await engine.dispose()
        logger.info("PostgreSQL 连接已关闭")


# ============================================
# MongoDB 配置
# ============================================

mongo_client: Optional[AsyncIOMotorClient] = None
mongo_db: Optional[AsyncIOMotorDatabase] = None


def init_mongodb() -> None:
    """初始化 MongoDB 连接"""
    global mongo_client, mongo_db
    
    mongo_client = AsyncIOMotorClient(
        settings.MONGO_URL,
        maxPoolSize=50,
        minPoolSize=10,
    )
    mongo_db = mongo_client[settings.MONGO_DB]
    
    logger.info(f"MongoDB 连接初始化: {settings.MONGO_HOST}:{settings.MONGO_PORT}")


def get_mongodb() -> AsyncIOMotorDatabase:
    """获取 MongoDB 数据库实例"""
    if mongo_db is None:
        raise RuntimeError("MongoDB 未初始化，请先调用 init_mongodb()")
    return mongo_db


async def close_mongodb() -> None:
    """关闭 MongoDB 连接"""
    global mongo_client
    if mongo_client:
        mongo_client.close()
        logger.info("MongoDB 连接已关闭")


# ============================================
# Redis 配置
# ============================================

redis_client: Optional[redis.Redis] = None


def init_redis() -> None:
    """初始化 Redis 连接"""
    global redis_client
    
    redis_client = redis.from_url(
        settings.REDIS_URL,
        encoding="utf-8",
        decode_responses=True,
    )
    
    logger.info(f"Redis 连接初始化: {settings.REDIS_HOST}:{settings.REDIS_PORT}")


def get_redis() -> redis.Redis:
    """获取 Redis 客户端实例"""
    if redis_client is None:
        raise RuntimeError("Redis 未初始化，请先调用 init_redis()")
    return redis_client


async def close_redis() -> None:
    """关闭 Redis 连接"""
    global redis_client
    if redis_client:
        await redis_client.close()
        logger.info("Redis 连接已关闭")


# ============================================
# 初始化所有数据库
# ============================================

def init_databases() -> None:
    """初始化所有数据库连接"""
    init_postgres()
    init_mongodb()
    init_redis()


async def close_databases() -> None:
    """关闭所有数据库连接"""
    await close_postgres()
    await close_mongodb()
    await close_redis()
