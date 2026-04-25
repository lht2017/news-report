"""
用户服务层
处理用户相关的业务逻辑
"""
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.postgres import User, PushConfig
from app.models.schemas import PushConfigUpdate


class UserService:
    """用户服务"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_user_by_id(self, user_id: str) -> Optional[User]:
        """根据ID获取用户"""
        result = await self.db.execute(
            select(User).where(User.id == user_id)
        )
        return result.scalar_one_or_none()
    
    async def create_user(
        self,
        user_id: str,
        nickname: Optional[str] = None,
        avatar: Optional[str] = None,
    ) -> User:
        """创建用户"""
        user = User(
            id=user_id,
            nickname=nickname or f"用户{user_id[:8]}",
            avatar=avatar,
        )
        
        self.db.add(user)
        await self.db.flush()
        await self.db.refresh(user)
        
        return user
    
    async def update_user(
        self,
        user_id: str,
        nickname: Optional[str] = None,
        avatar: Optional[str] = None,
    ) -> Optional[User]:
        """更新用户信息"""
        result = await self.db.execute(
            select(User).where(User.id == user_id)
        )
        user = result.scalar_one_or_none()
        
        if not user:
            return None
        
        if nickname is not None:
            user.nickname = nickname
        if avatar is not None:
            user.avatar = avatar
        
        await self.db.flush()
        await self.db.refresh(user)
        
        return user
    
    async def get_push_config(self, user_id: str) -> Optional[PushConfig]:
        """获取推送配置"""
        result = await self.db.execute(
            select(PushConfig).where(PushConfig.user_id == user_id)
        )
        return result.scalar_one_or_none()
    
    async def update_push_config(
        self,
        user_id: str,
        data: PushConfigUpdate,
    ) -> bool:
        """更新推送配置"""
        result = await self.db.execute(
            select(PushConfig).where(PushConfig.user_id == user_id)
        )
        config = result.scalar_one_or_none()
        
        if config:
            if data.webhook_url is not None:
                config.webhook_url = data.webhook_url
            if data.push_level is not None:
                config.push_level = data.push_level
            if data.push_time_start is not None:
                config.push_time_start = data.push_time_start
            if data.push_time_end is not None:
                config.push_time_end = data.push_time_end
            if data.enabled is not None:
                config.enabled = data.enabled
        else:
            config = PushConfig(
                user_id=user_id,
                webhook_url=data.webhook_url,
                push_level=data.push_level or 3,
                push_time_start=data.push_time_start or "09:00",
                push_time_end=data.push_time_end or "21:00",
                enabled=data.enabled if data.enabled is not None else True,
            )
            self.db.add(config)
        
        await self.db.flush()
        return True
    
    async def create_or_update_push_config(
        self,
        user_id: str,
        webhook_url: Optional[str] = None,
        push_level: int = 3,
        push_time_start: str = "09:00",
        push_time_end: str = "21:00",
        enabled: bool = True,
    ) -> PushConfig:
        """创建或更新推送配置"""
        result = await self.db.execute(
            select(PushConfig).where(PushConfig.user_id == user_id)
        )
        config = result.scalar_one_or_none()
        
        if config:
            config.webhook_url = webhook_url
            config.push_level = push_level
            config.push_time_start = push_time_start
            config.push_time_end = push_time_end
            config.enabled = enabled
        else:
            config = PushConfig(
                user_id=user_id,
                webhook_url=webhook_url,
                push_level=push_level,
                push_time_start=push_time_start,
                push_time_end=push_time_end,
                enabled=enabled,
            )
            self.db.add(config)
        
        await self.db.flush()
        await self.db.refresh(config)
        
        return config
