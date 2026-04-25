"""
敏感词识别器
用于董秘互动问答的敏感内容识别
"""
import re
from typing import List, Dict, Optional, Set
from pathlib import Path
from loguru import logger


class SensitiveWord:
    """敏感词"""
    
    def __init__(
        self,
        word: str,
        level: int,
        tag: str,
        pattern: Optional[str] = None,
    ):
        self.word = word
        self.level = level
        self.tag = tag
        self.pattern = pattern
        self._regex = None
        
        # 编译正则表达式
        if pattern:
            try:
                self._regex = re.compile(pattern, re.IGNORECASE)
            except re.error:
                self._regex = None
    
    def match(self, text: str) -> bool:
        """检查是否匹配"""
        # 先检查正则表达式
        if self._regex:
            if self._regex.search(text):
                return True
        
        # 再检查关键词
        if self.word in text:
            return True
        
        return False


class SensitiveDetector:
    """
    敏感词识别器
    
    功能:
    1. 加载敏感词库
    2. 支持关键词匹配和正则表达式匹配
    3. 返回敏感词及等级
    """
    
    def __init__(self, dict_path: Optional[str] = None):
        self.dict_path = dict_path or "data/sensitive_words.csv"
        self.sensitive_words: List[SensitiveWord] = []
        self._loaded = False
        
        # 加载词库
        self._load_dict()
    
    def _load_dict(self) -> None:
        """加载敏感词库"""
        path = Path(self.dict_path)
        
        if not path.exists():
            logger.warning(f"敏感词库文件不存在: {self.dict_path}")
            return
        
        with open(path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        for line in lines[1:]:  # 跳过表头
            parts = line.strip().split(',')
            if len(parts) < 3:
                continue
            
            word = parts[0].strip()
            level = int(parts[1].strip()) if parts[1].strip().isdigit() else 3
            tag = parts[2].strip()
            pattern = parts[3].strip() if len(parts) > 3 else None
            
            sensitive_word = SensitiveWord(
                word=word,
                level=level,
                tag=tag,
                pattern=pattern,
            )
            
            self.sensitive_words.append(sensitive_word)
        
        self._loaded = True
        logger.info(f"加载敏感词库: {len(self.sensitive_words)}个敏感词")
    
    def reload_dict(self) -> None:
        """重新加载敏感词库 (支持热更新)"""
        self.sensitive_words.clear()
        self._load_dict()
        logger.info("敏感词库已重新加载")
    
    def detect(self, text: str) -> List[Dict]:
        """
        检测敏感词
        
        Args:
            text: 待检测文本
            
        Returns:
            检测到的敏感词列表 [{"word": "xxx", "level": 5, "tag": "xxx"}, ...]
        """
        if not self._loaded:
            return []
        
        detected: List[Dict] = []
        detected_words: Set[str] = set()
        
        for sw in self.sensitive_words:
            if sw.match(text):
                # 避免重复
                if sw.word not in detected_words:
                    detected.append({
                        "word": sw.word,
                        "level": sw.level,
                        "tag": sw.tag,
                    })
                    detected_words.add(sw.word)
        
        return detected
    
    def get_tags(self, text: str, min_level: int = 3) -> List[str]:
        """
        获取敏感标签
        
        Args:
            text: 待检测文本
            min_level: 最低敏感等级
            
        Returns:
            敏感标签列表
        """
        detected = self.detect(text)
        
        tags = set()
        for item in detected:
            if item["level"] >= min_level:
                tags.add(item["tag"])
        
        return list(tags)
    
    def get_max_level(self, text: str) -> int:
        """
        获取最高敏感等级
        
        Args:
            text: 待检测文本
            
        Returns:
            最高敏感等级 (1-5)
        """
        detected = self.detect(text)
        
        if not detected:
            return 1
        
        return max(item["level"] for item in detected)
    
    def is_high_priority(self, text: str, threshold: int = 4) -> bool:
        """
        判断是否为高优先级
        
        Args:
            text: 待检测文本
            threshold: 高优先级阈值
            
        Returns:
            是否为高优先级
        """
        max_level = self.get_max_level(text)
        return max_level >= threshold


# 全局检测器实例
_detector: Optional[SensitiveDetector] = None


def get_detector() -> SensitiveDetector:
    """获取全局检测器实例"""
    global _detector
    if _detector is None:
        _detector = SensitiveDetector()
    return _detector
