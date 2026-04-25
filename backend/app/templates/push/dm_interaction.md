{# 董秘互动问答推送模板 #}
## 💬 **董秘互动**

**股票**: <font color="info">{{ stock.code }} {{ stock.name }}</font>

---

**投资者提问**:
> {{ question }}

**董秘回复**:
> {{ answer }}

{% if sensitive_tags %}
**敏感标签**: {% for tag in sensitive_tags %}<font color="warning">{{ tag }}</font> {% endfor %}
{% endif %}

**回复时间**: {{ answer_time }}

{% if is_high_priority %}
> ⚠️ **高优先级问答**
{% endif %}
