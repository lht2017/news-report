{# 重大快讯推送模板 #}
## 🔴 **{{ title }}**

> **来源**: {{ source }} | **时间**: {{ publish_time }}
> **重要性**: {% for i in range(importance_level) %}⭐{% endfor %}

{{ summary }}

{% if tags %}
**题材标签**: {% for tag in tags %}`{{ tag }}` {% endfor %}
{% endif %}

{% if related_stocks %}
**关联股票**: {% for stock in related_stocks %}[{{ stock.code }} {{ stock.name }}] {% endfor %}
{% endif %}

[查看原文]({{ original_url }})
