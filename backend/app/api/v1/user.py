"""
用户相关 API 路由
"""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_postgres_session
from app.models.schemas import (
    ApiResponse,
    UserInfoResponse,
    PushConfigResponse,
    PushConfigUpdate,
)
from app.services.user_service import UserService

router = APIRouter()

TEMP_USER_ID = "temp-user-001"


@router.get("/info", summary="获取用户信息")
async def get_user_info(
    db: AsyncSession = Depends(get_postgres_session),
) -> ApiResponse[UserInfoResponse]:
    """获取用户信息"""
    service = UserService(db)
    user = await service.get_user_by_id(TEMP_USER_ID)
    if not user:
        return ApiResponse(data=UserInfoResponse(
            id=TEMP_USER_ID,
            nickname="临时用户",
            avatar=None,
            created_at=0,
        ))
    
    return ApiResponse(data=UserInfoResponse(
        id=user.id,
        nickname=user.nickname or "临时用户",
        avatar=user.avatar,
        created_at=int(user.created_at.timestamp() * 1000),
    ))


@router.get("/push-config", summary="获取推送配置")
async def get_push_config(
    db: AsyncSession = Depends(get_postgres_session),
) -> ApiResponse[PushConfigResponse]:
    """获取推送配置"""
    service = UserService(db)
    config = await service.get_push_config(TEMP_USER_ID)
    if not config:
        return ApiResponse(data=PushConfigResponse(
            user_id=TEMP_USER_ID,
            webhook_url=None,
            push_level=3,
            push_time_start="09:00",
            push_time_end="21:00",
            enabled=False,
        ))
    
    return ApiResponse(data=PushConfigResponse(
        user_id=config.user_id,
        webhook_url=config.webhook_url,
        push_level=config.push_level,
        push_time_start=config.push_time_start,
        push_time_end=config.push_time_end,
        enabled=config.enabled,
    ))


@router.put("/push-config", summary="更新推送配置")
async def update_push_config(
    data: PushConfigUpdate,
    db: AsyncSession = Depends(get_postgres_session),
) -> ApiResponse[bool]:
    """更新推送配置"""
    service = UserService(db)
    result = await service.update_push_config(TEMP_USER_ID, data)
    return ApiResponse(data=result)
