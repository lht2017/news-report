"""
股票相关 API 路由
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_postgres_session
from app.models.schemas import (
    ApiResponse,
    PaginatedResponse,
    StockItem,
    MarketListResponse,
    IndustryListResponse,
)
from app.services.stock_service import StockService

router = APIRouter()


@router.get("/list", summary="获取股票列表")
async def get_stock_list(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, alias="pageSize", description="每页数量"),
    market: Optional[str] = Query(None, description="市场筛选"),
    industry: Optional[str] = Query(None, description="行业筛选"),
    keyword: Optional[str] = Query(None, description="关键词搜索"),
    order_by: str = Query("code", alias="orderBy", description="排序字段"),
    order: str = Query("asc", description="排序方式: asc/desc"),
    db: AsyncSession = Depends(get_postgres_session),
) -> ApiResponse[PaginatedResponse]:
    """获取股票列表，支持分页、筛选、排序"""
    service = StockService(db)
    result = await service.get_stock_list(
        page=page,
        page_size=page_size,
        market=market,
        industry=industry,
        keyword=keyword,
        order_by=order_by,
        order=order,
    )
    return ApiResponse(data=result)


@router.get("/{stock_code}", summary="获取股票详情")
async def get_stock_detail(
    stock_code: str,
    db: AsyncSession = Depends(get_postgres_session),
) -> ApiResponse[StockItem]:
    """根据代码获取股票详情"""
    service = StockService(db)
    result = await service.get_stock_by_code(stock_code)
    if not result:
        raise HTTPException(status_code=404, detail="股票不存在")
    return ApiResponse(data=StockItem(
        code=result.code,
        name=result.name,
        market=result.market,
    ))


@router.get("/search/keyword", summary="搜索股票")
async def search_stocks(
    keyword: str = Query(..., min_length=1, description="关键词"),
    limit: int = Query(20, ge=1, le=50, description="数量限制"),
    db: AsyncSession = Depends(get_postgres_session),
) -> ApiResponse[List[StockItem]]:
    """根据关键词搜索股票（代码或名称）"""
    service = StockService(db)
    result = await service.search_stocks(keyword, limit)
    return ApiResponse(data=result)


@router.get("/markets/all", summary="获取所有市场")
async def get_all_markets(
    db: AsyncSession = Depends(get_postgres_session),
) -> ApiResponse[MarketListResponse]:
    """获取所有市场列表"""
    service = StockService(db)
    markets = await service.get_all_markets()
    return ApiResponse(data=MarketListResponse(markets=markets))


@router.get("/industries/all", summary="获取所有行业")
async def get_all_industries(
    db: AsyncSession = Depends(get_postgres_session),
) -> ApiResponse[IndustryListResponse]:
    """获取所有行业列表"""
    service = StockService(db)
    industries = await service.get_all_industries()
    return ApiResponse(data=IndustryListResponse(industries=industries))
