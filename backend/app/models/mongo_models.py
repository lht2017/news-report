from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field
from bson import ObjectId


class PyObjectId(str):
    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid ObjectId")
        return str(v)


class StockItem(BaseModel):
    code: str = Field(..., description="股票代码")
    name: str = Field(..., description="股票名称")
    market: str = Field(..., description="所属市场: SH/SZ/HK/US")


class NewsItemDB(BaseModel):
    id: str = Field(..., description="消息唯一业务ID")
    title: str = Field(..., description="消息标题")
    content: str = Field(..., description="消息完整内容")
    summary: str = Field(..., description="消息摘要")
    source: str = Field(..., description="来源平台")
    source_logo: str = Field(..., alias="sourceLogo", description="来源Logo")
    publish_time: datetime = Field(..., alias="publishTime", description="发布时间")
    tags: List[str] = Field(default_factory=list, description="题材标签")
    related_stocks: List[StockItem] = Field(default_factory=list, alias="relatedStocks", description="关联股票")
    original_url: str = Field(..., alias="originalUrl", description="原文链接")
    importance_level: int = Field(default=3, ge=1, le=5, alias="importanceLevel", description="重要性等级")
    is_flash: bool = Field(default=False, alias="isFlash", description="是否快讯")
    created_at: datetime = Field(default_factory=datetime.utcnow, alias="createdAt")
    updated_at: datetime = Field(default_factory=datetime.utcnow, alias="updatedAt")

    class Config:
        populate_by_name = True
        json_encoders = {
            datetime: lambda v: v.timestamp() * 1000
        }


class NewsItemCreate(BaseModel):
    title: str
    content: str
    summary: str
    source: str
    source_logo: str
    publish_time: datetime
    tags: List[str] = []
    related_stocks: List[StockItem] = []
    original_url: str
    importance_level: int = 3
    is_flash: bool = False


class DmInteractionDB(BaseModel):
    id: str = Field(..., description="问答唯一业务ID")
    stock: StockItem = Field(..., description="对应股票")
    question: str = Field(..., description="投资者提问")
    answer: str = Field(..., description="董秘回复")
    question_time: datetime = Field(..., alias="questionTime", description="提问时间")
    answer_time: datetime = Field(..., alias="answerTime", description="回复时间")
    sensitive_tags: List[str] = Field(default_factory=list, alias="sensitiveTags", description="敏感标签")
    is_high_priority: bool = Field(default=False, alias="isHighPriority", description="是否高优先级")
    created_at: datetime = Field(default_factory=datetime.utcnow, alias="createdAt")
    updated_at: datetime = Field(default_factory=datetime.utcnow, alias="updatedAt")

    class Config:
        populate_by_name = True
        json_encoders = {
            datetime: lambda v: v.timestamp() * 1000
        }


class DmInteractionCreate(BaseModel):
    stock: StockItem
    question: str
    answer: str
    question_time: datetime
    answer_time: datetime
    sensitive_tags: List[str] = []
    is_high_priority: bool = False
