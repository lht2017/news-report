"""
董秘问答相关 API 路由
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, Query, HTTPException
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.database import get_mongodb
from app.models.schemas import (
    ApiResponse,
    PaginatedResponse,
    DmInteractionResponse,
    TagListResponse,
    MarketListResponse,
)
from app.services.dm_service import DmService

router = APIRouter()


@router.get("/list", summary="获取董秘问答列表")
async def get_dm_list(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, alias="pageSize", description="每页数量"),
    stock_code: Optional[str] = Query(None, alias="stockCode", description="股票代码"),
    sensitive_tag: Optional[str] = Query(None, alias="sensitiveTag", description="敏感标签"),
    market: Optional[str] = Query(None, description="市场"),
    keyword: Optional[str] = Query(None, description="关键词搜索"),
    is_high_priority: Optional[bool] = Query(None, alias="isHighPriority", description="是否高优先级"),
    start_time: Optional[int] = Query(None, alias="startTime", description="开始时间戳(ms)"),
    end_time: Optional[int] = Query(None, alias="endTime", description="结束时间戳(ms)"),
    order_by: str = Query("answerTime", alias="orderBy", description="排序字段"),
    order: str = Query("desc", description="排序方式: asc/desc"),
    db: AsyncIOMotorDatabase = Depends(get_mongodb),
) -> ApiResponse[PaginatedResponse]:
    """获取董秘问答列表，支持分页、筛选、排序"""
    service = DmService(db)
    result = await service.get_dm_list(
        page=page,
        page_size=page_size,
        stock_code=stock_code,
        sensitive_tag=sensitive_tag,
        market=market,
        keyword=keyword,
        is_high_priority=is_high_priority,
        start_time=start_time,
        end_time=end_time,
        order_by=order_by,
        order=order,
    )
    return ApiResponse(data=result)


@router.get("/{dm_id}", summary="获取问答详情")
async def get_dm_detail(
    dm_id: str,
    db: AsyncIOMotorDatabase = Depends(get_mongodb),
) -> ApiResponse[DmInteractionResponse]:
    """根据ID获取问答详情"""
    service = DmService(db)
    result = await service.get_dm_by_id(dm_id)
    if not result:
        raise HTTPException(status_code=404, detail="问答不存在")
    return ApiResponse(data=DmInteractionResponse(**result))


@router.get("/stock/{stock_code}", summary="获取股票相关问答")
async def get_stock_dm_list(
    stock_code: str,
    limit: int = Query(10, ge=1, le=50, description="数量限制"),
    db: AsyncIOMotorDatabase = Depends(get_mongodb),
) -> ApiResponse[List[DmInteractionResponse]]:
    """获取指定股票的问答列表"""
    service = DmService(db)
    result = await service.get_stock_dm_list(stock_code, limit)
    return ApiResponse(data=[DmInteractionResponse(**d) for d in result])


@router.get("/hot/list", summary="获取热点问答")
async def get_hot_dm(
    limit: int = Query(20, ge=1, le=50, description="数量限制"),
    db: AsyncIOMotorDatabase = Depends(get_mongodb),
) -> ApiResponse[List[DmInteractionResponse]]:
    """获取热点问答（高优先级）"""
    service = DmService(db)
    result = await service.get_hot_dm(limit)
    return ApiResponse(data=[DmInteractionResponse(**d) for d in result])


@router.get("/tags/all", summary="获取所有敏感标签")
async def get_all_sensitive_tags(
    db: AsyncIOMotorDatabase = Depends(get_mongodb),
) -> ApiResponse[TagListResponse]:
    """获取所有敏感标签列表"""
    service = DmService(db)
    tags = await service.get_all_sensitive_tags()
    return ApiResponse(data=TagListResponse(tags=tags))


@router.get("/markets/all", summary="获取所有市场")
async def get_all_markets(
    db: AsyncIOMotorDatabase = Depends(get_mongodb),
) -> ApiResponse[MarketListResponse]:
    """获取所有市场列表"""
    service = DmService(db)
    markets = await service.get_all_markets()
    return ApiResponse(data=MarketListResponse(markets=markets))
