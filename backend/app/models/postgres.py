"""
PostgreSQL 数据模型
使用 SQLAlchemy 2.0 异步 ORM
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, Enum as SQLEnum
from sqlalchemy.sql import func
from app.core.database import Base
import enum


class SubscribeType(str, enum.Enum):
    """订阅类型枚举"""
    TAG = "tag"
    STOCK = "stock"
    DM = "dm"


class Stock(Base):
    """股票基础信息表"""
    __tablename__ = "stocks"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    code = Column(String(10), unique=True, nullable=False, index=True, comment="股票代码")
    name = Column(String(50), nullable=False, comment="股票名称")
    market = Column(String(10), nullable=False, comment="所属市场: SH/SZ/HK/US")
    industry = Column(String(50), nullable=True, comment="所属行业")
    is_active = Column(Boolean, default=True, comment="是否活跃")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    def __repr__(self) -> str:
        return f"<Stock {self.code} {self.name}>"


class User(Base):
    """用户基础信息表"""
    __tablename__ = "users"
    
    id = Column(String(64), primary_key=True, comment="用户ID (UUID)")
    nickname = Column(String(50), nullable=True, comment="昵称")
    avatar = Column(String(500), nullable=True, comment="头像URL")
    email = Column(String(100), unique=True, nullable=True, comment="邮箱")
    phone = Column(String(20), unique=True, nullable=True, comment="手机号")
    is_active = Column(Boolean, default=True, comment="是否激活")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    def __repr__(self) -> str:
        return f"<User {self.id}>"


class Subscribe(Base):
    """用户订阅表"""
    __tablename__ = "subscribes"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(String(64), index=True, nullable=False, comment="用户ID")
    type = Column(SQLEnum(SubscribeType), nullable=False, comment="订阅类型: tag/stock/dm")
    target_id = Column(String(100), index=True, nullable=False, comment="订阅目标ID")
    target_name = Column(String(100), nullable=False, comment="订阅目标名称")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    def __repr__(self) -> str:
        return f"<Subscribe {self.user_id} {self.type} {self.target_name}>"


class PushConfig(Base):
    """推送配置表"""
    __tablename__ = "push_configs"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(String(64), unique=True, index=True, nullable=False, comment="用户ID")
    webhook_url = Column(String(500), nullable=True, comment="Webhook URL")
    push_level = Column(Integer, default=3, comment="推送级别阈值 (1-5)")
    push_time_start = Column(String(10), default="09:00", comment="推送开始时间")
    push_time_end = Column(String(10), default="21:00", comment="推送结束时间")
    enabled = Column(Boolean, default=True, comment="是否启用推送")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    def __repr__(self) -> str:
        return f"<PushConfig {self.user_id}>"


class SystemConfig(Base):
    """系统配置表"""
    __tablename__ = "system_configs"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    key = Column(String(100), unique=True, nullable=False, comment="配置键")
    value = Column(Text, nullable=True, comment="配置值")
    description = Column(String(500), nullable=True, comment="配置说明")
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    def __repr__(self) -> str:
        return f"<SystemConfig {self.key}>"


class Collection(Base):
    """用户收藏表"""
    __tablename__ = "collections"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(String(64), index=True, nullable=False, comment="用户ID")
    type = Column(String(20), nullable=False, comment="收藏类型: news/dm")
    target_id = Column(String(100), index=True, nullable=False, comment="收藏目标ID")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    def __repr__(self) -> str:
        return f"<Collection {self.user_id} {self.type} {self.target_id}>"
