"""
Pydantic 数据模型定义
用于 API 请求/响应的数据验证
"""
from datetime import datetime
from typing import List, Optional, Any, Generic, TypeVar
from pydantic import BaseModel, Field, ConfigDict


# ============================================
# 通用响应模型
# ============================================

T = TypeVar("T")


class ApiResponse(BaseModel, Generic[T]):
    """统一API响应格式"""
    code: int = Field(default=200, description="状态码: 200成功, 400参数错误, 404未找到, 500服务器错误")
    message: str = Field(default="success", description="提示信息")
    data: T = Field(..., description="响应数据")
    timestamp: int = Field(
        default_factory=lambda: int(datetime.now().timestamp() * 1000),
        description="时间戳(毫秒)"
    )
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "code": 200,
                "message": "success",
                "data": {},
                "timestamp": 1699999999999
            }
        }
    )


class PaginatedResponse(BaseModel, Generic[T]):
    """分页响应模型"""
    list: List[Any] = Field(default_factory=list, description="数据列表")
    total: int = Field(default=0, description="总数")
    page: int = Field(default=1, description="当前页码")
    page_size: int = Field(default=20, alias="pageSize", description="每页数量")
    has_more: bool = Field(default=False, alias="hasMore", description="是否有更多")
    
    model_config = ConfigDict(
        populate_by_name=True
    )


# ============================================
# 股票相关模型
# ============================================

class StockItem(BaseModel):
    """股票信息模型"""
    code: str = Field(..., description="股票代码")
    name: str = Field(..., description="股票名称")
    market: str = Field(default="SZ", description="所属市场: SH/SZ/HK/US")


class StockListResponse(BaseModel):
    """股票列表响应"""
    items: List[StockItem]
    total: int


# ============================================
# 新闻相关模型
# ============================================

class NewsItemResponse(BaseModel):
    """新闻响应模型"""
    id: str = Field(..., description="消息ID")
    title: str = Field(..., description="标题")
    content: str = Field(..., description="内容")
    summary: str = Field(default="", description="摘要")
    source: str = Field(..., description="来源")
    source_logo: str = Field(default="", alias="sourceLogo", description="来源Logo")
    publish_time: int = Field(default=0, alias="publishTime", description="发布时间戳(ms)")
    tags: List[str] = Field(default_factory=list, description="题材标签")
    related_stocks: List[StockItem] = Field(default_factory=list, alias="relatedStocks", description="关联股票")
    original_url: str = Field(default="", alias="originalUrl", description="原文链接")
    importance_level: int = Field(default=3, alias="importanceLevel", ge=1, le=5, description="重要性等级")
    is_flash: bool = Field(default=False, alias="isFlash", description="是否快讯")
    
    model_config = ConfigDict(
        populate_by_name=True
    )


class NewsQueryParams(BaseModel):
    """新闻查询参数"""
    page: int = Field(default=1, ge=1, description="页码")
    page_size: int = Field(default=20, ge=1, le=100, alias="pageSize", description="每页数量")
    tag: Optional[str] = Field(default=None, description="题材标签筛选")
    source: Optional[str] = Field(default=None, description="来源筛选")
    importance: Optional[int] = Field(default=None, ge=1, le=5, description="重要性筛选")
    keyword: Optional[str] = Field(default=None, description="关键词搜索")
    start_time: Optional[int] = Field(default=None, alias="startTime", description="开始时间戳(ms)")
    end_time: Optional[int] = Field(default=None, alias="endTime", description="结束时间戳(ms)")
    order_by: str = Field(default="publishTime", alias="orderBy", description="排序字段")
    order: str = Field(default="desc", description="排序方式: asc/desc")
    
    model_config = ConfigDict(
        populate_by_name=True
    )


# ============================================
# 董秘互动相关模型
# ============================================

class DmInteractionResponse(BaseModel):
    """董秘互动响应模型"""
    id: str = Field(..., description="问答ID")
    stock: StockItem = Field(..., description="股票信息")
    question: str = Field(..., description="提问内容")
    answer: str = Field(..., description="回复内容")
    question_time: int = Field(default=0, alias="questionTime", description="提问时间戳(ms)")
    answer_time: int = Field(default=0, alias="answerTime", description="回复时间戳(ms)")
    sensitive_tags: List[str] = Field(default_factory=list, alias="sensitiveTags", description="敏感标签")
    is_high_priority: bool = Field(default=False, alias="isHighPriority", description="是否高优先级")
    
    model_config = ConfigDict(
        populate_by_name=True
    )


class DmQueryParams(BaseModel):
    """董秘互动查询参数"""
    page: int = Field(default=1, ge=1, description="页码")
    page_size: int = Field(default=20, ge=1, le=100, alias="pageSize", description="每页数量")
    stock_code: Optional[str] = Field(default=None, alias="stockCode", description="股票代码")
    sensitive_tag: Optional[str] = Field(default=None, alias="sensitiveTag", description="敏感标签")
    market: Optional[str] = Field(default=None, description="市场")
    keyword: Optional[str] = Field(default=None, description="关键词")
    start_time: Optional[int] = Field(default=None, alias="startTime", description="开始时间戳(ms)")
    end_time: Optional[int] = Field(default=None, alias="endTime", description="结束时间戳(ms)")
    order_by: str = Field(default="answerTime", alias="orderBy", description="排序字段")
    order: str = Field(default="desc", description="排序方式: asc/desc")
    
    model_config = ConfigDict(
        populate_by_name=True
    )


# ============================================
# 订阅相关模型
# ============================================

class SubscribeItemResponse(BaseModel):
    """订阅响应模型"""
    id: int = Field(..., description="订阅ID")
    user_id: str = Field(..., alias="userId", description="用户ID")
    type: str = Field(..., description="订阅类型: tag/stock/dm")
    target_id: str = Field(..., alias="targetId", description="目标ID")
    target_name: str = Field(..., alias="targetName", description="目标名称")
    created_at: int = Field(..., alias="createTime", description="创建时间戳(ms)")
    
    model_config = ConfigDict(
        populate_by_name=True
    )


class SubscribeCreate(BaseModel):
    """创建订阅请求"""
    type: str = Field(..., description="订阅类型: tag/stock/dm")
    target_id: str = Field(..., alias="targetId", description="目标ID")
    target_name: str = Field(..., alias="targetName", description="目标名称")
    
    model_config = ConfigDict(
        populate_by_name=True
    )


class SubscribeDelete(BaseModel):
    """取消订阅请求"""
    type: str = Field(..., description="订阅类型: tag/stock/dm")
    target_id: str = Field(..., alias="targetId", description="目标ID")
    
    model_config = ConfigDict(
        populate_by_name=True
    )


# ============================================
# 用户相关模型
# ============================================

class UserInfoResponse(BaseModel):
    """用户信息响应"""
    id: str = Field(..., description="用户ID")
    nickname: str = Field(..., description="昵称")
    avatar: Optional[str] = Field(default=None, description="头像URL")
    created_at: int = Field(..., alias="createdAt", description="创建时间戳(ms)")
    
    model_config = ConfigDict(
        populate_by_name=True
    )


class PushConfigResponse(BaseModel):
    """推送配置响应"""
    user_id: str = Field(..., alias="userId", description="用户ID")
    webhook_url: Optional[str] = Field(default=None, alias="webhookUrl", description="Webhook URL")
    push_level: int = Field(default=3, alias="pushLevel", description="推送级别阈值")
    push_time_start: str = Field(default="09:00", alias="pushTimeStart", description="推送开始时间")
    push_time_end: str = Field(default="21:00", alias="pushTimeEnd", description="推送结束时间")
    enabled: bool = Field(default=True, description="是否启用")
    
    model_config = ConfigDict(
        populate_by_name=True
    )


class PushConfigUpdate(BaseModel):
    """更新推送配置请求"""
    webhook_url: Optional[str] = Field(default=None, alias="webhookUrl", description="Webhook URL")
    push_level: Optional[int] = Field(default=None, alias="pushLevel", ge=1, le=5, description="推送级别阈值")
    push_time_start: Optional[str] = Field(default=None, alias="pushTimeStart", description="推送开始时间")
    push_time_end: Optional[str] = Field(default=None, alias="pushTimeEnd", description="推送结束时间")
    enabled: Optional[bool] = Field(default=None, description="是否启用")
    
    model_config = ConfigDict(
        populate_by_name=True
    )


# ============================================
# 收藏相关模型
# ============================================

class CollectionItemResponse(BaseModel):
    """收藏响应模型"""
    id: int = Field(..., description="收藏ID")
    user_id: str = Field(..., alias="userId", description="用户ID")
    type: str = Field(..., description="收藏类型: news/dm")
    target_id: str = Field(..., alias="targetId", description="目标ID")
    created_at: int = Field(..., alias="createTime", description="创建时间戳(ms)")
    
    model_config = ConfigDict(
        populate_by_name=True
    )


class CollectionCreate(BaseModel):
    """创建收藏请求"""
    type: str = Field(..., description="收藏类型: news/dm")
    target_id: str = Field(..., alias="targetId", description="目标ID")
    
    model_config = ConfigDict(
        populate_by_name=True
    )


# ============================================
# 标签和筛选相关模型
# ============================================

class TagListResponse(BaseModel):
    """标签列表响应"""
    tags: List[str] = Field(..., description="标签列表")


class SourceListResponse(BaseModel):
    """来源列表响应"""
    sources: List[str] = Field(..., description="来源列表")


class MarketListResponse(BaseModel):
    """市场列表响应"""
    markets: List[str] = Field(..., description="市场列表")


class IndustryListResponse(BaseModel):
    """行业列表响应"""
    industries: List[str] = Field(..., description="行业列表")
