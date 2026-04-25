"""
新闻相关 API 路由
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, Query, HTTPException
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.database import get_mongodb
from app.models.schemas import (
    ApiResponse,
    PaginatedResponse,
    NewsItemResponse,
    TagListResponse,
    SourceListResponse,
)
from app.services.news_service import NewsService

router = APIRouter()


@router.get("/list", summary="获取新闻列表")
async def get_news_list(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, alias="pageSize", description="每页数量"),
    tag: Optional[str] = Query(None, description="题材标签筛选"),
    source: Optional[str] = Query(None, description="来源筛选"),
    importance: Optional[int] = Query(None, ge=1, le=5, description="重要性筛选"),
    keyword: Optional[str] = Query(None, description="关键词搜索"),
    start_time: Optional[int] = Query(None, alias="startTime", description="开始时间戳(ms)"),
    end_time: Optional[int] = Query(None, alias="endTime", description="结束时间戳(ms)"),
    order_by: str = Query("publishTime", alias="orderBy", description="排序字段"),
    order: str = Query("desc", description="排序方式: asc/desc"),
    db: AsyncIOMotorDatabase = Depends(get_mongodb),
) -> ApiResponse[PaginatedResponse]:
    """获取新闻列表，支持分页、筛选、排序"""
    service = NewsService(db)
    result = await service.get_news_list(
        page=page,
        page_size=page_size,
        tag=tag,
        source=source,
        importance=importance,
        keyword=keyword,
        start_time=start_time,
        end_time=end_time,
        order_by=order_by,
        order=order,
    )
    return ApiResponse(data=result)


@router.get("/{news_id}", summary="获取新闻详情")
async def get_news_detail(
    news_id: str,
    db: AsyncIOMotorDatabase = Depends(get_mongodb),
) -> ApiResponse[NewsItemResponse]:
    """根据ID获取新闻详情"""
    service = NewsService(db)
    result = await service.get_news_by_id(news_id)
    if not result:
        raise HTTPException(status_code=404, detail="新闻不存在")
    return ApiResponse(data=NewsItemResponse(**result))


@router.get("/{news_id}/related", summary="获取相关新闻")
async def get_related_news(
    news_id: str,
    limit: int = Query(10, ge=1, le=50, description="数量限制"),
    db: AsyncIOMotorDatabase = Depends(get_mongodb),
) -> ApiResponse[List[NewsItemResponse]]:
    """获取相关新闻推荐"""
    service = NewsService(db)
    result = await service.get_related_news(news_id, limit)
    return ApiResponse(data=[NewsItemResponse(**n) for n in result])


@router.get("/flash/list", summary="获取快讯列表")
async def get_flash_news(
    limit: int = Query(10, ge=1, le=50, description="数量限制"),
    db: AsyncIOMotorDatabase = Depends(get_mongodb),
) -> ApiResponse[List[NewsItemResponse]]:
    """获取快讯列表"""
    service = NewsService(db)
    result = await service.get_flash_news(limit)
    return ApiResponse(data=[NewsItemResponse(**n) for n in result])


@router.get("/hot/list", summary="获取热点新闻")
async def get_hot_news(
    limit: int = Query(20, ge=1, le=50, description="数量限制"),
    db: AsyncIOMotorDatabase = Depends(get_mongodb),
) -> ApiResponse[List[NewsItemResponse]]:
    """获取热点新闻（5星重大消息）"""
    service = NewsService(db)
    result = await service.get_hot_news(limit)
    return ApiResponse(data=[NewsItemResponse(**n) for n in result])


@router.get("/tags/all", summary="获取所有标签")
async def get_all_tags(
    db: AsyncIOMotorDatabase = Depends(get_mongodb),
) -> ApiResponse[TagListResponse]:
    """获取所有标签列表"""
    service = NewsService(db)
    tags = await service.get_all_tags()
    return ApiResponse(data=TagListResponse(tags=tags))


@router.get("/sources/all", summary="获取所有来源")
async def get_all_sources(
    db: AsyncIOMotorDatabase = Depends(get_mongodb),
) -> ApiResponse[SourceListResponse]:
    """获取所有来源列表"""
    service = NewsService(db)
    sources = await service.get_all_sources()
    return ApiResponse(data=SourceListResponse(sources=sources))
