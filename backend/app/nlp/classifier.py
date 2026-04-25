"""
题材分类器
支持关键词匹配和NLP模型两种模式
"""
import asyncio
import json
from pathlib import Path
from typing import List, Dict, Optional, Set
from datetime import datetime
from loguru import logger

from app.nlp.utils import JiebaTokenizer, TextProcessor
from app.core.config import settings


class TopicTag:
    """题材标签"""
    
    def __init__(
        self,
        name: str,
        short_name: str = "",
        aliases: List[str] = None,
        stock_codes: List[str] = None,
        industry: str = "",
        heat_level: int = 3,
    ):
        self.name = name
        self.short_name = short_name or name
        self.aliases = aliases or []
        self.stock_codes = stock_codes or []
        self.industry = industry
        self.heat_level = heat_level
        
        # 构建匹配词集合
        self.match_words: Set[str] = set()
        self.match_words.add(name)
        self.match_words.add(short_name)
        self.match_words.update(self.aliases)


class TopicClassifier:
    """
    题材分类器
    
    支持两种模式:
    1. 关键词匹配模式: 快速、低延迟
    2. NLP模型模式: 准确、高延迟
    """
    
    def __init__(self, topic_dict_path: Optional[str] = None):
        self.topic_dict_path = topic_dict_path or "data/topic_tags.csv"
        self.topics: Dict[str, TopicTag] = {}
        self.word_to_topic: Dict[str, str] = {}
        self._model = None
        self._model_loaded = False
        
        # 加载题材词库
        self._load_topic_dict()
    
    def _load_topic_dict(self) -> None:
        """加载题材词库"""
        path = Path(self.topic_dict_path)
        
        if not path.exists():
            logger.warning(f"题材词库文件不存在: {self.topic_dict_path}")
            return
        
        with open(path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            
        for line in lines[1:]:  # 跳过表头
            parts = line.strip().split(',')
            if len(parts) < 6:
                continue
            
            name = parts[0].strip()
            short_name = parts[1].strip()
            aliases = parts[2].split('|') if parts[2] else []
            stock_codes = parts[3].split('|') if parts[3] else []
            industry = parts[4].strip()
            heat_level = int(parts[5].strip()) if parts[5].strip().isdigit() else 3
            
            topic = TopicTag(
                name=name,
                short_name=short_name,
                aliases=[a.strip() for a in aliases if a.strip()],
                stock_codes=[s.strip() for s in stock_codes if s.strip()],
                industry=industry,
                heat_level=heat_level,
            )
            
            self.topics[name] = topic
            
            # 构建词到题材的映射
            for word in topic.match_words:
                self.word_to_topic[word] = name
        
        logger.info(f"加载题材词库: {len(self.topics)}个题材")
    
    def reload_topic_dict(self) -> None:
        """重新加载题材词库 (支持热更新)"""
        self.topics.clear()
        self.word_to_topic.clear()
        self._load_topic_dict()
        logger.info("题材词库已重新加载")
    
    def classify_by_keywords(self, text: str, max_tags: int = 3) -> List[str]:
        """
        关键词匹配模式分类
        
        Args:
            text: 待分类文本
            max_tags: 最大返回标签数
            
        Returns:
            题材标签列表
        """
        if not text:
            return []
        
        # 分词
        words = JiebaTokenizer.cut(text)
        
        # 匹配题材
        matched_topics: Dict[str, int] = {}
        
        for word in words:
            if word in self.word_to_topic:
                topic_name = self.word_to_topic[word]
                matched_topics[topic_name] = matched_topics.get(topic_name, 0) + 1
        
        # 也检查完整文本中的别名
        for topic in self.topics.values():
            for alias in topic.aliases:
                if alias in text:
                    matched_topics[topic.name] = matched_topics.get(topic.name, 0) + 1
        
        # 按匹配次数排序，返回前max_tags个
        sorted_topics = sorted(
            matched_topics.items(),
            key=lambda x: x[1],
            reverse=True
        )
        
        return [t[0] for t in sorted_topics[:max_tags]]
    
    async def classify_by_model(self, text: str, max_tags: int = 3) -> List[str]:
        """
        NLP模型模式分类
        
        Args:
            text: 待分类文本
            max_tags: 最大返回标签数
            
        Returns:
            题材标签列表
        """
        # 懒加载模型
        if not self._model_loaded:
            await self._load_model()
        
        if self._model is None:
            # 模型加载失败，降级到关键词匹配
            return self.classify_by_keywords(text, max_tags)
        
        try:
            # 使用异步封装进行推理
            result = await asyncio.to_thread(
                self._model_classify,
                text
            )
            return result[:max_tags]
        except Exception as e:
            logger.error(f"模型分类失败: {e}")
            return self.classify_by_keywords(text, max_tags)
    
    def _model_classify(self, text: str) -> List[str]:
        """模型分类 (同步方法)"""
        # TODO: 实现实际的模型推理
        # 这里使用关键词匹配作为后备
        return self.classify_by_keywords(text)
    
    async def _load_model(self) -> None:
        """懒加载NLP模型"""
        if self._model_loaded:
            return
        
        try:
            # TODO: 加载实际的模型
            # from transformers import pipeline
            # self._model = pipeline("text-classification", model="xxx")
            logger.info("NLP模型加载完成")
            self._model_loaded = True
        except Exception as e:
            logger.error(f"NLP模型加载失败: {e}")
            self._model_loaded = True  # 标记为已尝试加载
    
    def classify(
        self,
        text: str,
        max_tags: int = 3,
        use_model: bool = False,
    ) -> List[str]:
        """
        分类入口
        
        Args:
            text: 待分类文本
            max_tags: 最大返回标签数
            use_model: 是否使用NLP模型
            
        Returns:
            题材标签列表
        """
        if use_model:
            # 异步方法需要用 asyncio.run
            try:
                loop = asyncio.get_event_loop()
            except RuntimeError:
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
            
            return loop.run_until_complete(
                self.classify_by_model(text, max_tags)
            )
        else:
            return self.classify_by_keywords(text, max_tags)
    
    def get_related_stocks(self, tags: List[str]) -> List[str]:
        """
        获取题材关联的股票代码
        
        Args:
            tags: 题材标签列表
            
        Returns:
            股票代码列表
        """
        stock_codes = set()
        
        for tag in tags:
            if tag in self.topics:
                stock_codes.update(self.topics[tag].stock_codes)
        
        return list(stock_codes)
    
    def get_topic_heat(self, tag: str) -> int:
        """
        获取题材热度等级
        
        Args:
            tag: 题材标签
            
        Returns:
            热度等级 (1-5)
        """
        if tag in self.topics:
            return self.topics[tag].heat_level
        return 3


# 全局分类器实例
_classifier: Optional[TopicClassifier] = None


def get_classifier() -> TopicClassifier:
    """获取全局分类器实例"""
    global _classifier
    if _classifier is None:
        _classifier = TopicClassifier()
    return _classifier
