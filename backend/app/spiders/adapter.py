"""
爬虫适配器抽象基类
所有平台爬虫必须实现此接口
"""
from abc import ABC, abstractmethod
from typing import List, Dict, Optional
from datetime import datetime


class SpiderAdapter(ABC):
    """
    爬虫适配器抽象基类
    所有平台爬虫必须实现此接口
    """
    
    @property
    @abstractmethod
    def source(self) -> str:
        """返回来源平台枚举值"""
        pass
    
    @property
    @abstractmethod
    def source_logo(self) -> str:
        """返回来源平台Logo URL"""
        pass
    
    @abstractmethod
    async def fetch_latest_data(self, limit: int = 20) -> List[Dict]:
        """
        增量抓取最新数据
        
        Args:
            limit: 抓取数量限制
            
        Returns:
            原始数据列表
        """
        pass
    
    @abstractmethod
    async def parse_data(self, raw_data: Dict) -> Optional[Dict]:
        """
        解析原始数据，转换为统一的业务模型
        
        Args:
            raw_data: 原始数据字典
            
        Returns:
            转换后的业务模型字典，如果解析失败返回None
        """
        pass
    
    @abstractmethod
    async def check_health(self) -> bool:
        """
        健康检查
        
        Returns:
            平台是否可正常访问
        """
        pass
    
    @abstractmethod
    def get_data_type(self) -> str:
        """
        获取数据类型
        
        Returns:
            'news' 或 'dm'
        """
        pass


class NewsSpiderAdapter(SpiderAdapter):
    """新闻爬虫适配器基类"""
    
    def get_data_type(self) -> str:
        return "news"
    
    def create_news_item(
        self,
        id: str,
        title: str,
        content: str,
        summary: str,
        source: str,
        source_logo: str,
        publish_time: datetime,
        tags: List[str],
        related_stocks: List[Dict],
        original_url: str,
        importance_level: int = 3,
        is_flash: bool = False,
    ) -> Dict:
        """创建新闻数据字典"""
        return {
            "id": id,
            "title": title,
            "content": content,
            "summary": summary[:100] if len(summary) > 100 else summary,
            "source": source,
            "sourceLogo": source_logo,
            "publishTime": publish_time,
            "tags": tags,
            "relatedStocks": related_stocks,
            "originalUrl": original_url,
            "importanceLevel": importance_level,
            "isFlash": is_flash,
            "createdAt": datetime.utcnow(),
            "updatedAt": datetime.utcnow(),
        }


class DmSpiderAdapter(SpiderAdapter):
    """董秘问答爬虫适配器基类"""
    
    def get_data_type(self) -> str:
        return "dm"
    
    def create_dm_item(
        self,
        id: str,
        stock: Dict,
        question: str,
        answer: str,
        question_time: datetime,
        answer_time: datetime,
        sensitive_tags: List[str],
        is_high_priority: bool = False,
    ) -> Dict:
        """创建董秘问答数据字典"""
        return {
            "id": id,
            "stock": stock,
            "question": question,
            "answer": answer,
            "questionTime": question_time,
            "answerTime": answer_time,
            "sensitiveTags": sensitive_tags,
            "isHighPriority": is_high_priority,
            "createdAt": datetime.utcnow(),
            "updatedAt": datetime.utcnow(),
        }
