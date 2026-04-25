"""
重要性评级器
基于多维度综合打分
"""
from typing import List, Dict, Optional
from datetime import datetime
from loguru import logger

from app.nlp.utils import JiebaTokenizer


class ImportanceRater:
    """
    重要性评级器
    
    评级维度:
    1. 来源权重
    2. 关键词敏感等级
    3. 题材热度
    4. 关联股票数量
    """
    
    # 来源权重配置
    SOURCE_WEIGHTS = {
        "REUTERS": 5,       # 路透社
        "YICAI": 5,         # 第一财经
        "EASTMONEY": 4,     # 东方财富
        "THS": 4,           # 同花顺
        "X": 4,             # X (Twitter)
        "SINA": 3,          # 新浪财经
        "TENCENT": 3,       # 腾讯财经
        "DEFAULT": 3,       # 默认
    }
    
    # 敏感关键词等级配置
    SENSITIVE_KEYWORDS = {
        # 5级 - 重大消息
        5: [
            "重大合同", "重大资产重组", "并购重组", "借壳上市",
            "熔断", "暴跌", "暴涨", "黑天鹅", "灰犀牛",
            "退市", "破产", "违约", "爆雷",
            "技术突破", "研发成功", "取得突破",
        ],
        # 4级 - 重要消息
        4: [
            "业绩预增", "业绩大幅增长", "净利润增长",
            "中标", "签订合同", "获得订单",
            "增持", "减持", "回购",
            "股权激励", "股权变动",
            "新产品发布", "产品量产",
            "战略合作", "签署协议",
        ],
        # 3级 - 普通消息
        3: [
            "业绩", "财报", "年报", "季报",
            "分红", "派息", "送股",
            "调研", "接待调研",
            "产能扩张", "新建产线",
        ],
    }
    
    # 利好关键词
    POSITIVE_KEYWORDS = [
        "利好", "增长", "盈利", "中标", "突破", "创新高",
        "增持", "回购", "分红", "业绩预增", "扭亏",
    ]
    
    # 利空关键词
    NEGATIVE_KEYWORDS = [
        "利空", "亏损", "下降", "减持", "违约", "爆雷",
        "诉讼", "处罚", "调查", "退市", "破产",
    ]
    
    def __init__(self):
        # 构建关键词到等级的映射
        self.keyword_to_level: Dict[str, int] = {}
        for level, keywords in self.SENSITIVE_KEYWORDS.items():
            for kw in keywords:
                self.keyword_to_level[kw] = level
        
        logger.info("重要性评级器初始化完成")
    
    def rate(
        self,
        title: str,
        content: str,
        source: str,
        tags: List[str] = None,
        related_stocks: List[Dict] = None,
        topic_heat_levels: Dict[str, int] = None,
    ) -> int:
        """
        综合评级
        
        Args:
            title: 标题
            content: 内容
            source: 来源
            tags: 题材标签
            related_stocks: 关联股票
            topic_heat_levels: 题材热度映射
            
        Returns:
            重要性等级 (1-5)
        """
        score = 0
        
        # 1. 来源权重 (基础分)
        source_weight = self.SOURCE_WEIGHTS.get(source, self.SOURCE_WEIGHTS["DEFAULT"])
        score += source_weight
        
        # 2. 关键词敏感等级
        text = f"{title} {content}"
        keyword_level = self._get_keyword_level(text)
        score += keyword_level
        
        # 3. 题材热度
        if tags and topic_heat_levels:
            max_heat = max(
                (topic_heat_levels.get(tag, 3) for tag in tags),
                default=3
            )
            if max_heat >= 5:
                score += 1
        
        # 4. 关联股票数量
        if related_stocks and len(related_stocks) >= 3:
            score += 1
        
        # 5. 标题敏感词加分
        title_level = self._get_keyword_level(title)
        if title_level >= 4:
            score += 1
        
        # 转换为1-5等级
        if score >= 10:
            return 5
        elif score >= 8:
            return 4
        elif score >= 6:
            return 3
        elif score >= 4:
            return 2
        else:
            return 1
    
    def _get_keyword_level(self, text: str) -> int:
        """
        获取关键词敏感等级
        
        Args:
            text: 文本内容
            
        Returns:
            敏感等级 (1-5)
        """
        max_level = 1
        
        for keyword, level in self.keyword_to_level.items():
            if keyword in text:
                max_level = max(max_level, level)
        
        return max_level
    
    def get_sentiment(self, text: str) -> str:
        """
        判断利好/利空属性
        
        Args:
            text: 文本内容
            
        Returns:
            'positive' / 'negative' / 'neutral'
        """
        positive_count = sum(1 for kw in self.POSITIVE_KEYWORDS if kw in text)
        negative_count = sum(1 for kw in self.NEGATIVE_KEYWORDS if kw in text)
        
        if positive_count > negative_count:
            return "positive"
        elif negative_count > positive_count:
            return "negative"
        else:
            return "neutral"
    
    def is_flash_news(self, title: str, content: str, importance_level: int) -> bool:
        """
        判断是否为快讯
        
        Args:
            title: 标题
            content: 内容
            importance_level: 重要性等级
            
        Returns:
            是否为快讯
        """
        # 5星消息自动标记为快讯
        if importance_level == 5:
            return True
        
        # 标题包含快讯关键词
        flash_keywords = ["快讯", "闪报", "突发", "紧急", "重磅"]
        if any(kw in title for kw in flash_keywords):
            return True
        
        return False


# 全局评级器实例
_rater: Optional[ImportanceRater] = None


def get_rater() -> ImportanceRater:
    """获取全局评级器实例"""
    global _rater
    if _rater is None:
        _rater = ImportanceRater()
    return _rater
