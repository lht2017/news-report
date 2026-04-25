"""
订阅服务层
处理订阅相关的业务逻辑
"""
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_

from app.models.postgres import Subscribe, SubscribeType
from app.models.schemas import SubscribeItemResponse


class SubscribeService:
    """订阅服务"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_user_subscribes(
        self,
        user_id: str,
        subscribe_type: Optional[str] = None,
    ) -> List[SubscribeItemResponse]:
        """获取用户订阅列表"""
        query = select(Subscribe).where(Subscribe.user_id == user_id)
        
        if subscribe_type:
            try:
                st = SubscribeType(subscribe_type)
                query = query.where(Subscribe.type == st)
            except ValueError:
                pass
        
        query = query.order_by(Subscribe.created_at.desc())
        
        result = await self.db.execute(query)
        subscribes = result.scalars().all()
        
        return [
            SubscribeItemResponse(
                id=sub.id,
                user_id=sub.user_id,
                type=sub.type.value,
                target_id=sub.target_id,
                target_name=sub.target_name,
                created_at=int(sub.created_at.timestamp() * 1000),
            )
            for sub in subscribes
        ]
    
    async def create_subscribe(
        self,
        user_id: str,
        subscribe_type: str,
        target_id: str,
        target_name: str,
    ) -> Subscribe:
        """创建订阅"""
        try:
            st = SubscribeType(subscribe_type)
        except ValueError:
            raise ValueError(f"Invalid subscribe type: {subscribe_type}")
        
        subscribe = Subscribe(
            user_id=user_id,
            type=st,
            target_id=target_id,
            target_name=target_name,
        )
        
        self.db.add(subscribe)
        await self.db.flush()
        await self.db.refresh(subscribe)
        
        return subscribe
    
    async def delete_subscribe(
        self,
        user_id: str,
        subscribe_type: str,
        target_id: str,
    ) -> bool:
        """取消订阅"""
        try:
            st = SubscribeType(subscribe_type)
        except ValueError:
            return False
        
        result = await self.db.execute(
            select(Subscribe).where(
                and_(
                    Subscribe.user_id == user_id,
                    Subscribe.type == st,
                    Subscribe.target_id == target_id,
                )
            )
        )
        subscribe = result.scalar_one_or_none()
        
        if subscribe:
            await self.db.delete(subscribe)
            return True
        
        return False
    
    async def is_subscribed(
        self,
        user_id: str,
        subscribe_type: str,
        target_id: str,
    ) -> bool:
        """检查是否已订阅"""
        try:
            st = SubscribeType(subscribe_type)
        except ValueError:
            return False
        
        result = await self.db.execute(
            select(Subscribe).where(
                and_(
                    Subscribe.user_id == user_id,
                    Subscribe.type == st,
                    Subscribe.target_id == target_id,
                )
            )
        )
        return result.scalar_one_or_none() is not None
    
    async def get_subscribed_stocks(self, user_id: str) -> List[str]:
        """获取用户订阅的股票代码列表"""
        result = await self.db.execute(
            select(Subscribe.target_id).where(
                and_(
                    Subscribe.user_id == user_id,
                    Subscribe.type == SubscribeType.STOCK,
                )
            )
        )
        return [row[0] for row in result.all()]
    
    async def get_subscribed_tags(self, user_id: str) -> List[str]:
        """获取用户订阅的标签列表"""
        result = await self.db.execute(
            select(Subscribe.target_id).where(
                and_(
                    Subscribe.user_id == user_id,
                    Subscribe.type == SubscribeType.TAG,
                )
            )
        )
        return [row[0] for row in result.all()]
