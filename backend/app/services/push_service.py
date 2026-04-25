"""
推送服务核心模块
支持企业微信群机器人Webhook推送
"""
import asyncio
import json
from typing import Optional, List, Dict, Any
from datetime import datetime, timezone, timedelta
import aiohttp
from jinja2 import Environment, FileSystemLoader, select_autoescape
from loguru import logger

from app.core.config import settings
from app.core.database import get_redis


class WeChatPushService:
    """企业微信群机器人推送服务"""
    
    def __init__(self):
        self.session: Optional[aiohttp.ClientSession] = None
        self.template_env = Environment(
            loader=FileSystemLoader("app/templates/push"),
            autoescape=select_autoescape(["md", "markdown"]),
        )
        self._redis = None
        self.max_retries = 3
        self.timeout = 10
    
    async def _get_redis(self):
        """获取Redis客户端"""
        if self._redis is None:
            self._redis = get_redis()
        return self._redis
    
    async def _get_session(self) -> aiohttp.ClientSession:
        """获取HTTP会话"""
        if self.session is None or self.session.closed:
            timeout = aiohttp.ClientTimeout(total=self.timeout)
            self.session = aiohttp.ClientSession(timeout=timeout)
        return self.session
    
    async def close(self):
        """关闭会话"""
        if self.session and not self.session.closed:
            await self.session.close()
    
    async def send_text(
        self,
        webhook_url: str,
        content: str,
        mentioned_list: Optional[List[str]] = None,
        mentioned_mobile_list: Optional[List[str]] = None,
    ) -> bool:
        """
        发送文本消息
        
        Args:
            webhook_url: 企业微信Webhook地址
            content: 文本内容
            mentioned_list: @用户ID列表
            mentioned_mobile_list: @用户手机号列表
        """
        data = {
            "msgtype": "text",
            "text": {
                "content": content,
            }
        }
        
        if mentioned_list:
            data["text"]["mentioned_list"] = mentioned_list
        if mentioned_mobile_list:
            data["text"]["mentioned_mobile_list"] = mentioned_mobile_list
        
        return await self._send_request(webhook_url, data)
    
    async def send_markdown(
        self,
        webhook_url: str,
        content: str,
    ) -> bool:
        """
        发送Markdown消息
        
        Args:
            webhook_url: 企业微信Webhook地址
            content: Markdown内容
        """
        data = {
            "msgtype": "markdown",
            "markdown": {
                "content": content,
            }
        }
        
        return await self._send_request(webhook_url, data)
    
    async def _send_request(
        self,
        webhook_url: str,
        data: Dict[str, Any],
    ) -> bool:
        """
        发送HTTP请求到企业微信
        
        Args:
            webhook_url: Webhook地址
            data: 请求数据
        """
        for attempt in range(self.max_retries):
            try:
                session = await self._get_session()
                async with session.post(
                    webhook_url,
                    json=data,
                    headers={"Content-Type": "application/json"},
                ) as response:
                    result = await response.json()
                    
                    if result.get("errcode") == 0:
                        logger.info(f"推送成功: {webhook_url[:50]}...")
                        return True
                    else:
                        logger.error(f"推送失败: {result}")
                        
            except asyncio.TimeoutError:
                logger.warning(f"推送超时，第{attempt + 1}次重试")
            except aiohttp.ClientError as e:
                logger.error(f"推送请求异常: {e}，第{attempt + 1}次重试")
            except Exception as e:
                logger.error(f"推送未知异常: {e}")
                break
            
            if attempt < self.max_retries - 1:
                await asyncio.sleep(1 * (attempt + 1))
        
        return False
    
    def render_template(
        self,
        template_name: str,
        context: Dict[str, Any],
    ) -> str:
        """
        渲染Jinja2模板
        
        Args:
            template_name: 模板文件名
            context: 模板上下文
        """
        try:
            template = self.template_env.get_template(template_name)
            return template.render(**context)
        except Exception as e:
            logger.error(f"模板渲染失败: {e}")
            return ""
    
    async def check_push_frequency(
        self,
        user_id: str,
        push_type: str,
        target_id: str,
        interval_minutes: int = 5,
    ) -> bool:
        """
        检查推送频率，避免刷屏
        
        Args:
            user_id: 用户ID
            push_type: 推送类型 (tag/stock/dm)
            target_id: 目标ID
            interval_minutes: 间隔分钟数
        
        Returns:
            True表示可以推送，False表示需要跳过
        """
        try:
            redis = await self._get_redis()
            key = f"push:last:{user_id}:{push_type}:{target_id}"
            
            last_push = await redis.get(key)
            if last_push:
                logger.debug(f"推送频率限制: {key}")
                return False
            
            await redis.setex(key, interval_minutes * 60, datetime.now().isoformat())
            return True
            
        except Exception as e:
            logger.error(f"检查推送频率异常: {e}")
            return True
    
    async def check_push_time(
        self,
        push_time_start: str,
        push_time_end: str,
    ) -> bool:
        """
        检查当前时间是否在允许推送的时间范围内
        
        Args:
            push_time_start: 开始时间 (HH:MM)
            push_time_end: 结束时间 (HH:MM)
        """
        try:
            now = datetime.now()
            current_time = now.strftime("%H:%M")
            
            if push_time_start <= push_time_end:
                return push_time_start <= current_time <= push_time_end
            else:
                return current_time >= push_time_start or current_time <= push_time_end
                
        except Exception as e:
            logger.error(f"检查推送时间异常: {e}")
            return True
    
    async def push_flash_news(
        self,
        webhook_url: str,
        news: Dict[str, Any],
    ) -> bool:
        """
        推送重大快讯
        
        Args:
            webhook_url: Webhook地址
            news: 新闻数据
        """
        context = {
            "title": news.get("title", ""),
            "source": news.get("source", ""),
            "publish_time": news.get("publishTime", ""),
            "summary": news.get("summary", ""),
            "importance_level": news.get("importanceLevel", 3),
            "original_url": news.get("originalUrl", ""),
            "tags": news.get("tags", []),
            "related_stocks": news.get("relatedStocks", []),
        }
        
        content = self.render_template("flash_news.md", context)
        if not content:
            return False
        
        return await self.send_markdown(webhook_url, content)
    
    async def push_dm_interaction(
        self,
        webhook_url: str,
        dm: Dict[str, Any],
    ) -> bool:
        """
        推送董秘互动问答
        
        Args:
            webhook_url: Webhook地址
            dm: 董秘问答数据
        """
        context = {
            "stock": dm.get("stock", {}),
            "question": dm.get("question", ""),
            "answer": dm.get("answer", ""),
            "question_time": dm.get("questionTime", ""),
            "answer_time": dm.get("answerTime", ""),
            "sensitive_tags": dm.get("sensitiveTags", []),
            "is_high_priority": dm.get("isHighPriority", False),
        }
        
        content = self.render_template("dm_interaction.md", context)
        if not content:
            return False
        
        return await self.send_markdown(webhook_url, content)
    
    async def push_daily_report(
        self,
        webhook_url: str,
        report_type: str,
        news_list: List[Dict[str, Any]],
        dm_list: List[Dict[str, Any]],
        time_range: Dict[str, Any],
    ) -> bool:
        """
        推送早报/午盘/晚报
        
        Args:
            webhook_url: Webhook地址
            report_type: 报告类型 (morning/noon/evening)
            news_list: 新闻列表
            dm_list: 董秘问答列表
            time_range: 时间范围
        """
        context = {
            "report_type": report_type,
            "news_list": news_list,
            "dm_list": dm_list,
            "time_range": time_range,
            "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        }
        
        template_name = f"{report_type}_report.md"
        content = self.render_template(template_name, context)
        if not content:
            return False
        
        return await self.send_markdown(webhook_url, content)
    
    async def push_subscription_alert(
        self,
        webhook_url: str,
        subscription_type: str,
        target_name: str,
        content_preview: str,
    ) -> bool:
        """
        推送订阅提醒
        
        Args:
            webhook_url: Webhook地址
            subscription_type: 订阅类型
            target_name: 订阅目标名称
            content_preview: 内容预览
        """
        context = {
            "subscription_type": subscription_type,
            "target_name": target_name,
            "content_preview": content_preview,
            "alert_time": datetime.now().strftime("%H:%M"),
        }
        
        content = self.render_template("subscription_alert.md", context)
        if not content:
            return False
        
        return await self.send_markdown(webhook_url, content)


push_service = WeChatPushService()
