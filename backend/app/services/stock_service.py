"""
股票服务层
处理股票相关的业务逻辑
"""
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_, func

from app.models.postgres import Stock
from app.models.schemas import StockItem, PaginatedResponse


class StockService:
    """股票服务"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_stock_list(
        self,
        page: int = 1,
        page_size: int = 20,
        market: Optional[str] = None,
        industry: Optional[str] = None,
        keyword: Optional[str] = None,
        order_by: str = "code",
        order: str = "asc",
    ) -> PaginatedResponse:
        """获取股票列表"""
        query = select(Stock).where(Stock.is_active == True)
        
        if market and market != "all":
            query = query.where(Stock.market == market)
        if industry:
            query = query.where(Stock.industry == industry)
        if keyword:
            query = query.where(
                or_(
                    Stock.code.contains(keyword),
                    Stock.name.contains(keyword),
                )
            )
        
        order_column = getattr(Stock, order_by, Stock.code)
        if order == "desc":
            query = query.order_by(order_column.desc())
        else:
            query = query.order_by(order_column.asc())
        
        offset = (page - 1) * page_size
        query = query.offset(offset).limit(page_size)
        
        result = await self.db.execute(query)
        stocks = result.scalars().all()
        
        count_query = select(func.count(Stock.id)).where(Stock.is_active == True)
        if market and market != "all":
            count_query = count_query.where(Stock.market == market)
        if industry:
            count_query = count_query.where(Stock.industry == industry)
        if keyword:
            count_query = count_query.where(
                or_(
                    Stock.code.contains(keyword),
                    Stock.name.contains(keyword),
                )
            )
        
        count_result = await self.db.execute(count_query)
        total = count_result.scalar() or 0
        
        items = [
            StockItem(
                code=stock.code,
                name=stock.name,
                market=stock.market,
            )
            for stock in stocks
        ]
        
        return PaginatedResponse(
            list=items,
            total=total,
            page=page,
            page_size=page_size,
            has_more=offset + page_size < total,
        )
    
    async def get_stock_by_code(self, code: str) -> Optional[Stock]:
        """根据代码获取股票"""
        result = await self.db.execute(
            select(Stock).where(Stock.code == code, Stock.is_active == True)
        )
        return result.scalar_one_or_none()
    
    async def search_stocks(self, keyword: str, limit: int = 20) -> List[StockItem]:
        """搜索股票"""
        query = select(Stock).where(
            Stock.is_active == True,
            or_(
                Stock.code.contains(keyword),
                Stock.name.contains(keyword),
            )
        ).limit(limit)
        
        result = await self.db.execute(query)
        stocks = result.scalars().all()
        
        return [
            StockItem(
                code=stock.code,
                name=stock.name,
                market=stock.market,
            )
            for stock in stocks
        ]
    
    async def get_all_markets(self) -> List[str]:
        """获取所有市场"""
        result = await self.db.execute(
            select(Stock.market).distinct().where(Stock.is_active == True)
        )
        markets = [row[0] for row in result.all()]
        return sorted(markets)
    
    async def get_all_industries(self) -> List[str]:
        """获取所有行业"""
        result = await self.db.execute(
            select(Stock.industry).distinct().where(
                Stock.is_active == True,
                Stock.industry.isnot(None)
            )
        )
        industries = [row[0] for row in result.all() if row[0]]
        return sorted(industries)
