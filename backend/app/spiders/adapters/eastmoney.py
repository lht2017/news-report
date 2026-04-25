"""
东方财富爬虫适配器
支持财经新闻和董秘问答抓取
"""
import re
import json
from datetime import datetime, timezone, timedelta
from typing import List, Dict, Optional
from urllib.parse import quote

from loguru import logger

from app.spiders.adapter import NewsSpiderAdapter, DmSpiderAdapter
from app.spiders.utils import AsyncHttpClient, DedupHelper, TimeParser, StreamProducer


class EastMoneyNewsSpider(NewsSpiderAdapter):
    """
    东方财富财经新闻爬虫
    
    反爬策略:
    1. 请求频率控制: 每秒不超过1次请求
    2. User-Agent随机化
    3. 支持代理IP
    
    抓取规则:
    - API: https://newsapi.eastmoney.com/kuaixun/v1/getlist_102_ajaxResult_50_1_.html
    - 返回JSON格式数据
    """
    
    SOURCE = "EASTMONEY"
    SOURCE_LOGO = "https://static.eastmoney.com/web/logo/logo.png"
    
    # API地址
    NEWS_API = "https://newsapi.eastmoney.com/kuaixun/v1/getlist_102_ajaxResult_50_{page}_.html"
    DETAIL_API = "https://newsapi.eastmoney.com/kuaixun/v1/getnewsinfo_{}.html"
    
    def __init__(self):
        self.http_client = AsyncHttpClient(rate_limit=1.0)
        self.dedup = DedupHelper()
        self.stream = StreamProducer()
    
    @property
    def source(self) -> str:
        return self.SOURCE
    
    @property
    def source_logo(self) -> str:
        return self.SOURCE_LOGO
    
    async def fetch_latest_data(self, limit: int = 20) -> List[Dict]:
        """抓取最新新闻列表"""
        try:
            url = self.NEWS_API.format(page=1)
            data = await self.http_client.get_json(url)
            
            news_list = data.get("batch", [])
            return news_list[:limit]
        except Exception as e:
            logger.error(f"东方财富新闻抓取失败: {e}")
            return []
    
    async def parse_data(self, raw_data: Dict) -> Optional[Dict]:
        """解析新闻数据"""
        try:
            news_id = raw_data.get("code", "")
            title = raw_data.get("title", "")
            summary = raw_data.get("digest", "") or raw_data.get("content", "")
            source_name = raw_data.get("source", "东方财富")
            show_time = raw_data.get("showtime", "")
            
            # 解析时间
            publish_time = TimeParser.parse(show_time, datetime.now(timezone.utc))
            if not publish_time:
                publish_time = datetime.now(timezone.utc)
            
            # 生成唯一ID
            unique_id = f"eastmoney_{news_id}"
            
            # 去重检查
            content_hash = DedupHelper.generate_hash(title, publish_time, summary)
            if await self.dedup.is_duplicate(self.SOURCE, content_hash):
                logger.debug(f"重复新闻: {title}")
                return None
            
            # 获取详情
            content = await self._fetch_content(news_id)
            
            # 提取标签和股票
            tags = self._extract_tags(raw_data)
            related_stocks = self._extract_stocks(raw_data)
            
            # 判断重要性
            importance_level = self._calculate_importance(title, summary)
            is_flash = "快讯" in title or "闪报" in title
            
            return self.create_news_item(
                id=unique_id,
                title=title,
                content=content or summary,
                summary=summary,
                source=source_name,
                source_logo=self.SOURCE_LOGO,
                publish_time=publish_time,
                tags=tags,
                related_stocks=related_stocks,
                original_url=f"https://finance.eastmoney.com/a/{news_id}.html",
                importance_level=importance_level,
                is_flash=is_flash,
            )
        except Exception as e:
            logger.error(f"解析东方财富新闻失败: {e}")
            return None
    
    async def _fetch_content(self, news_id: str) -> str:
        """获取新闻详情"""
        try:
            url = self.DETAIL_API.format(news_id)
            data = await self.http_client.get_json(url)
            return data.get("content", "")
        except Exception as e:
            logger.error(f"获取新闻详情失败: {e}")
            return ""
    
    def _extract_tags(self, raw_data: Dict) -> List[str]:
        """提取标签"""
        tags = []
        # 从标题和摘要中提取关键词
        text = f"{raw_data.get('title', '')} {raw_data.get('digest', '')}"
        
        # 预定义标签匹配
        tag_patterns = [
            r"人工智能|AI",
            r"半导体|芯片",
            r"新能源汽车|新能源",
            r"光伏",
            r"商业航天|航天",
            r"CPO",
            r"医药",
            r"金融科技",
            r"降息",
            r"美联储",
        ]
        
        for pattern in tag_patterns:
            if re.search(pattern, text):
                tag = re.search(pattern, text).group()
                if tag not in tags:
                    tags.append(tag)
        
        return tags[:5]
    
    def _extract_stocks(self, raw_data: Dict) -> List[Dict]:
        """提取关联股票"""
        stocks = []
        # 东方财富API中可能包含股票信息
        stock_list = raw_data.get("stocks", [])
        for stock in stock_list[:3]:
            stocks.append({
                "code": stock.get("code", ""),
                "name": stock.get("name", ""),
                "market": stock.get("market", "SZ"),
            })
        return stocks
    
    def _calculate_importance(self, title: str, summary: str) -> int:
        """计算重要性等级"""
        text = f"{title} {summary}"
        
        # 重大消息关键词
        critical_keywords = ["重大", "突破", "暴跌", "暴涨", "熔断", "黑天鹅"]
        for kw in critical_keywords:
            if kw in text:
                return 5
        
        # 重要消息关键词
        important_keywords = ["利好", "利空", "业绩", "重组", "并购", "中标"]
        for kw in important_keywords:
            if kw in text:
                return 4
        
        # 普通消息
        return 3
    
    async def check_health(self) -> bool:
        """健康检查"""
        try:
            url = self.NEWS_API.format(page=1)
            await self.http_client.get_json(url)
            return True
        except Exception:
            return False
    
    async def close(self):
        """关闭资源"""
        await self.http_client.close()


class EastMoneyDmSpider(DmSpiderAdapter):
    """
    东方财富董秘问答爬虫
    
    抓取规则:
    - 通过股票代码查询该股票的董秘问答
    - API: https://data.eastmoney.com/notices/stock/{stock_code}.html
    """
    
    SOURCE = "EASTMONEY_DM"
    SOURCE_LOGO = "https://static.eastmoney.com/web/logo/logo.png"
    
    # API地址
    DM_API = "https://data.eastmoney.com/api/stock/interaction/getlist"
    
    def __init__(self):
        self.http_client = AsyncHttpClient(rate_limit=0.5)
        self.dedup = DedupHelper()
        self.stream = StreamProducer()
    
    @property
    def source(self) -> str:
        return self.SOURCE
    
    @property
    def source_logo(self) -> str:
        return self.SOURCE_LOGO
    
    async def fetch_latest_data(self, limit: int = 20) -> List[Dict]:
        """抓取最新董秘问答"""
        try:
            # 这里需要股票代码列表，暂时返回空
            # 实际使用时需要传入股票代码
            return []
        except Exception as e:
            logger.error(f"东方财富董秘问答抓取失败: {e}")
            return []
    
    async def fetch_stock_dm(self, stock_code: str, limit: int = 20) -> List[Dict]:
        """抓取指定股票的董秘问答"""
        try:
            params = {
                "code": stock_code,
                "pagesize": limit,
                "pageindex": 1,
            }
            data = await self.http_client.get_json(self.DM_API, params=params)
            return data.get("data", [])
        except Exception as e:
            logger.error(f"抓取股票{stock_code}董秘问答失败: {e}")
            return []
    
    async def parse_data(self, raw_data: Dict) -> Optional[Dict]:
        """解析董秘问答数据"""
        try:
            question_id = raw_data.get("id", "")
            question = raw_data.get("question", "")
            answer = raw_data.get("answer", "")
            stock_code = raw_data.get("code", "")
            stock_name = raw_data.get("name", "")
            question_time = raw_data.get("questiondate", "")
            answer_time = raw_data.get("answerdate", "")
            
            # 解析时间
            q_time = TimeParser.parse(question_time, datetime.now(timezone.utc))
            a_time = TimeParser.parse(answer_time, datetime.now(timezone.utc))
            
            # 生成唯一ID
            unique_id = f"eastmoney_dm_{question_id}"
            
            # 去重检查
            content_hash = DedupHelper.generate_hash(question, a_time, answer)
            if await self.dedup.is_duplicate(self.SOURCE, content_hash):
                logger.debug(f"重复董秘问答: {question[:30]}")
                return None
            
            # 提取敏感标签
            sensitive_tags = self._extract_sensitive_tags(question, answer)
            
            # 判断是否高优先级
            is_high_priority = self._check_high_priority(sensitive_tags)
            
            return self.create_dm_item(
                id=unique_id,
                stock={
                    "code": stock_code,
                    "name": stock_name,
                    "market": "SZ" if stock_code.startswith("0") else "SH",
                },
                question=question,
                answer=answer,
                question_time=q_time,
                answer_time=a_time,
                sensitive_tags=sensitive_tags,
                is_high_priority=is_high_priority,
            )
        except Exception as e:
            logger.error(f"解析董秘问答失败: {e}")
            return None
    
    def _extract_sensitive_tags(self, question: str, answer: str) -> List[str]:
        """提取敏感标签"""
        text = f"{question} {answer}"
        tags = []
        
        sensitive_keywords = {
            "重大合同": ["重大合同", "大额订单", "中标"],
            "技术突破": ["技术突破", "研发成功", "专利"],
            "业绩预增": ["业绩预增", "业绩大幅增长", "净利润增长"],
            "资产重组": ["资产重组", "并购", "收购"],
            "股权变动": ["股权变动", "减持", "增持"],
        }
        
        for tag, keywords in sensitive_keywords.items():
            for kw in keywords:
                if kw in text:
                    tags.append(tag)
                    break
        
        return tags
    
    def _check_high_priority(self, sensitive_tags: List[str]) -> bool:
        """判断是否高优先级"""
        high_priority_tags = ["重大合同", "技术突破", "业绩预增"]
        return any(tag in high_priority_tags for tag in sensitive_tags)
    
    async def check_health(self) -> bool:
        """健康检查"""
        try:
            # 使用一个测试股票代码
            await self.fetch_stock_dm("000001", limit=1)
            return True
        except Exception:
            return False
    
    async def close(self):
        """关闭资源"""
        await self.http_client.close()
