from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Enum as SQLEnum
from sqlalchemy.sql import func
from app.core.database import Base
import enum


class SubscribeType(str, enum.Enum):
    TAG = "tag"
    STOCK = "stock"
    DM = "dm"


class Subscribe(Base):
    __tablename__ = "subscribes"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(String(64), index=True, nullable=False, comment="用户ID")
    type = Column(SQLEnum(SubscribeType), nullable=False, comment="订阅类型")
    target_id = Column(String(64), index=True, nullable=False, comment="订阅目标ID")
    target_name = Column(String(128), nullable=False, comment="订阅目标名称")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    __table_args__ = (
        {"comment": "用户订阅表"},
    )


class User(Base):
    __tablename__ = "users"

    id = Column(String(64), primary_key=True, comment="用户ID")
    username = Column(String(64), unique=True, index=True, nullable=False, comment="用户名")
    email = Column(String(128), unique=True, index=True, comment="邮箱")
    hashed_password = Column(String(256), nullable=False, comment="密码哈希")
    is_active = Column(Integer, default=1, comment="是否激活")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    __table_args__ = (
        {"comment": "用户表"},
    )
