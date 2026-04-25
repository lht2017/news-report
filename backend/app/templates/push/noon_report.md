{# 午盘推送模板 #}
## 📈 **午盘速递**

> 生成时间: {{ generated_at }}
> 时间范围: {{ time_range.start }} - {{ time_range.end }}

---

{% if news_list %}
### 📊 上午重要消息

{% for news in news_list %}
**{{ loop.index }}. {{ news.title }}**
> 来源: {{ news.source }} | 重要性: {% for i in range(news.importanceLevel) %}⭐{% endfor %}
> {% if news.related_stocks %}关联: {% for stock in news.related_stocks %}{{ stock.code }} {% endfor %}{% endif %}

{% endfor %}
{% endif %}

{% if dm_list %}
### 💬 董秘互动

{% for dm in dm_list %}
**{{ dm.stock.code }} {{ dm.stock.name }}**
> Q: {{ dm.question[:60] }}...

{% endfor %}
{% endif %}

---
*午间快讯，把握盘面动态！*
