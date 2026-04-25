{# 晚报推送模板 #}
## 🌙 **财经晚报**

> 生成时间: {{ generated_at }}
> 时间范围: {{ time_range.start }} - {{ time_range.end }}

---

{% if news_list %}
### 📊 今日重要消息

{% for news in news_list %}
**{{ loop.index }}. {{ news.title }}**
> 来源: {{ news.source }} | 重要性: {% for i in range(news.importanceLevel) %}⭐{% endfor %}
> {% if news.tags %}题材: {% for tag in news.tags %}`{{ tag }}` {% endfor %}{% endif %}

{% endfor %}
{% endif %}

{% if dm_list %}
### 💬 董秘互动精选

{% for dm in dm_list %}
**{{ dm.stock.code }} {{ dm.stock.name }}**
> Q: {{ dm.question[:50] }}...
> A: {{ dm.answer[:80] }}...

{% endfor %}
{% endif %}

---
*晚报送达，复盘今日市场！*
