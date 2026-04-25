"""
订阅相关 API 路由
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_postgres_session
from app.models.schemas import (
    ApiResponse,
    SubscribeItemResponse,
    SubscribeCreate,
    SubscribeDelete,
)
from app.services.subscribe_service import SubscribeService

router = APIRouter()

TEMP_USER_ID = "temp-user-001"


@router.get("/list", summary="获取用户订阅列表")
async def get_subscribe_list(
    subscribe_type: Optional[str] = Query(None, alias="type", description="订阅类型: tag/stock/dm"),
    db: AsyncSession = Depends(get_postgres_session),
) -> ApiResponse[List[SubscribeItemResponse]]:
    """获取用户订阅列表"""
    service = SubscribeService(db)
    result = await service.get_user_subscribes(TEMP_USER_ID, subscribe_type)
    return ApiResponse(data=result)


@router.post("/add", summary="添加订阅")
async def add_subscribe(
    data: SubscribeCreate,
    db: AsyncSession = Depends(get_postgres_session),
) -> ApiResponse[SubscribeItemResponse]:
    """添加订阅"""
    service = SubscribeService(db)
    
    is_exists = await service.is_subscribed(TEMP_USER_ID, data.type, data.target_id)
    if is_exists:
        raise HTTPException(status_code=400, detail="已订阅该目标")
    
    result = await service.create_subscribe(
        user_id=TEMP_USER_ID,
        subscribe_type=data.type,
        target_id=data.target_id,
        target_name=data.target_name,
    )
    return ApiResponse(data=SubscribeItemResponse(
        id=result.id,
        user_id=result.user_id,
        type=result.type.value,
        target_id=result.target_id,
        target_name=result.target_name,
        created_at=int(result.created_at.timestamp() * 1000),
    ))


@router.delete("/remove", summary="取消订阅")
async def remove_subscribe(
    data: SubscribeDelete,
    db: AsyncSession = Depends(get_postgres_session),
) -> ApiResponse[bool]:
    """取消订阅"""
    service = SubscribeService(db)
    result = await service.delete_subscribe(
        user_id=TEMP_USER_ID,
        subscribe_type=data.type,
        target_id=data.target_id,
    )
    if not result:
        raise HTTPException(status_code=404, detail="订阅不存在")
    return ApiResponse(data=True)


@router.get("/check", summary="检查是否已订阅")
async def check_subscribe(
    subscribe_type: str = Query(..., alias="type", description="订阅类型: tag/stock/dm"),
    target_id: str = Query(..., alias="targetId", description="目标ID"),
    db: AsyncSession = Depends(get_postgres_session),
) -> ApiResponse[bool]:
    """检查是否已订阅指定目标"""
    service = SubscribeService(db)
    result = await service.is_subscribed(TEMP_USER_ID, subscribe_type, target_id)
    return ApiResponse(data=result)


@router.get("/stocks", summary="获取订阅的股票列表")
async def get_subscribed_stocks(
    db: AsyncSession = Depends(get_postgres_session),
) -> ApiResponse[List[str]]:
    """获取用户订阅的股票代码列表"""
    service = SubscribeService(db)
    result = await service.get_subscribed_stocks(TEMP_USER_ID)
    return ApiResponse(data=result)


@router.get("/tags", summary="获取订阅的标签列表")
async def get_subscribed_tags(
    db: AsyncSession = Depends(get_postgres_session),
) -> ApiResponse[List[str]]:
    """获取用户订阅的标签列表"""
    service = SubscribeService(db)
    result = await service.get_subscribed_tags(TEMP_USER_ID)
    return ApiResponse(data=result)
