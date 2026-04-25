"""
NLP工具模块
包含分词、文本预处理等功能
"""
import re
import jieba
import jieba.analyse
from typing import List, Set, Optional
from pathlib import Path
from loguru import logger


class TextProcessor:
    """文本预处理工具"""
    
    # HTML标签清理正则
    HTML_TAG_PATTERN = re.compile(r'<[^>]+>', re.IGNORECASE)
    
    # 无关内容清理正则
    NOISE_PATTERNS = [
        re.compile(r'点击查看更多.*', re.IGNORECASE),
        re.compile(r'免责声明.*', re.IGNORECASE | re.DOTALL),
        re.compile(r'风险提示.*', re.IGNORECASE | re.DOTALL),
        re.compile(r'本文来自.*', re.IGNORECASE),
        re.compile(r'更多精彩内容.*', re.IGNORECASE),
        re.compile(r'\s+', re.IGNORECASE),
    ]
    
    # 表情符号清理
    EMOJI_PATTERN = re.compile(
        "["
        "\U0001F600-\U0001F64F"
        "\U0001F300-\U0001F5FF"
        "\U0001F680-\U0001F6FF"
        "\U0001F1E0-\U0001F1FF"
        "\U00002702-\U000027B0"
        "\U000024C2-\U0001F251"
        "]+",
        flags=re.UNICODE
    )
    
    @classmethod
    def clean_html(cls, text: str) -> str:
        """清理HTML标签"""
        if not text:
            return ""
        text = cls.HTML_TAG_PATTERN.sub('', text)
        return text.strip()
    
    @classmethod
    def clean_noise(cls, text: str) -> str:
        """清理无关内容"""
        if not text:
            return ""
        for pattern in cls.NOISE_PATTERNS:
            text = pattern.sub('', text)
        return text.strip()
    
    @classmethod
    def clean_emoji(cls, text: str) -> str:
        """清理表情符号"""
        if not text:
            return ""
        return cls.EMOJI_PATTERN.sub('', text)
    
    @classmethod
    def clean_all(cls, text: str) -> str:
        """完整清理流程"""
        if not text:
            return ""
        text = cls.clean_html(text)
        text = cls.clean_noise(text)
        text = cls.clean_emoji(text)
        # 清理多余空白
        text = re.sub(r'\s+', ' ', text)
        return text.strip()
    
    @classmethod
    def extract_summary(cls, content: str, max_length: int = 100) -> str:
        """
        提取摘要
        默认取前100字
        """
        if not content:
            return ""
        
        # 清理内容
        clean_content = cls.clean_all(content)
        
        # 截取前max_length字
        if len(clean_content) <= max_length:
            return clean_content
        
        # 在句号、问号、感叹号处截断
        summary = clean_content[:max_length]
        for sep in ['。', '！', '？', '；', '.', '!', '?', ';']:
            last_sep = summary.rfind(sep)
            if last_sep > max_length // 2:
                summary = summary[:last_sep + 1]
                break
        
        return summary


class JiebaTokenizer:
    """jieba分词器封装"""
    
    _initialized = False
    
    @classmethod
    def init(cls, user_dict_path: Optional[str] = None) -> None:
        """初始化分词器"""
        if cls._initialized:
            return
        
        # 加载用户词典
        if user_dict_path and Path(user_dict_path).exists():
            jieba.load_userdict(user_dict_path)
            logger.info(f"加载用户词典: {user_dict_path}")
        
        cls._initialized = True
        logger.info("jieba分词器初始化完成")
    
    @classmethod
    def cut(cls, text: str) -> List[str]:
        """
        分词
        
        Args:
            text: 待分词文本
            
        Returns:
            分词结果列表
        """
        if not cls._initialized:
            cls.init()
        
        return list(jieba.cut(text))
    
    @classmethod
    def extract_keywords(cls, text: str, top_k: int = 10) -> List[str]:
        """
        提取关键词
        
        Args:
            text: 文本内容
            top_k: 返回关键词数量
            
        Returns:
            关键词列表
        """
        if not cls._initialized:
            cls.init()
        
        keywords = jieba.analyse.extract_tags(text, topK=top_k)
        return keywords
    
    @classmethod
    def extract_tags_with_weight(cls, text: str, top_k: int = 10) -> List[tuple]:
        """
        提取关键词及权重
        
        Args:
            text: 文本内容
            top_k: 返回关键词数量
            
        Returns:
            (关键词, 权重) 列表
        """
        if not cls._initialized:
            cls.init()
        
        keywords = jieba.analyse.extract_tags(text, topK=top_k, withWeight=True)
        return keywords


class StockCodeExtractor:
    """股票代码提取器"""
    
    # 股票代码正则
    STOCK_CODE_PATTERNS = [
        re.compile(r'(?<!\d)(6\d{5})(?!\d)'),  # 沪市: 6开头
        re.compile(r'(?<!\d)(0\d{5})(?!\d)'),  # 深市主板: 0开头
        re.compile(r'(?<!\d)(3\d{5})(?!\d)'),  # 创业板: 3开头
        re.compile(r'(?<!\d)(688\d{3})(?!\d)'),  # 科创板: 688开头
    ]
    
    # 股票名称正则 (格式: 名称(代码) 或 名称【代码】)
    STOCK_NAME_PATTERN = re.compile(r'([^\s\(【]+)[\(【]([036]\d{5})[\)】]')
    
    @classmethod
    def extract_codes(cls, text: str) -> List[str]:
        """
        从文本中提取股票代码
        
        Args:
            text: 文本内容
            
        Returns:
            股票代码列表
        """
        codes = set()
        
        for pattern in cls.STOCK_CODE_PATTERNS:
            matches = pattern.findall(text)
            codes.update(matches)
        
        return list(codes)
    
    @classmethod
    def extract_stocks(cls, text: str) -> List[dict]:
        """
        从文本中提取股票信息
        
        Args:
            text: 文本内容
            
        Returns:
            股票信息列表 [{"code": "xxx", "name": "xxx"}, ...]
        """
        stocks = []
        
        # 提取 名称(代码) 格式
        matches = cls.STOCK_NAME_PATTERN.findall(text)
        for name, code in matches:
            stocks.append({
                "code": code,
                "name": name.strip(),
                "market": cls._get_market(code),
            })
        
        return stocks
    
    @classmethod
    def _get_market(cls, code: str) -> str:
        """根据代码判断市场"""
        if code.startswith('6'):
            return 'SH'
        elif code.startswith('0') or code.startswith('3'):
            return 'SZ'
        elif code.startswith('688'):
            return 'SH'
        else:
            return 'SZ'


def load_csv_dict(file_path: str, key_col: int = 0, value_col: int = 1) -> dict:
    """
    加载CSV词典
    
    Args:
        file_path: CSV文件路径
        key_col: 键列索引
        value_col: 值列索引
        
    Returns:
        字典
    """
    result = {}
    path = Path(file_path)
    
    if not path.exists():
        logger.warning(f"词典文件不存在: {file_path}")
        return result
    
    with open(path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
        for line in lines[1:]:  # 跳过表头
            parts = line.strip().split(',')
            if len(parts) > max(key_col, value_col):
                key = parts[key_col].strip()
                value = parts[value_col].strip()
                result[key] = value
    
    logger.info(f"加载词典: {file_path}, 条目数: {len(result)}")
    return result
