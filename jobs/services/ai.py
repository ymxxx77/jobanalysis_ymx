import json
import re

import requests

try:
    from jobvis.secrets import ZHIPU_API_KEY
except Exception:
    ZHIPU_API_KEY = ""

API_URL = "https://open.bigmodel.cn/api/paas/v4/chat/completions"
MODEL = "glm-4-flash"

PROMPT = """你是招聘数据查询助手。把用户的话解析成 JSON，只输出 JSON，不要任何解释和代码块标记。

字段：
- city: 城市名（如"北京"），没提到就 null
- keyword: 技术关键词（如"Python"、"算法"、"前端"），没提到就 null
- min_salary: 最低月薪，单位 K（"20K以上"→20），没提到就 null
- education: 学历（"本科"/"硕士"/"大专"），没提到就 null
- experience: 经验（"1-3年"/"3-5年"/"5-10年"），没提到就 null

用户输入：{text}"""


def call_llm(text, timeout=30):
    if not ZHIPU_API_KEY:
        raise RuntimeError("没有配置 ZHIPU_API_KEY（检查 jobvis/secrets.py）")

    resp = requests.post(
        API_URL,
        headers={
            "Authorization": f"Bearer {ZHIPU_API_KEY}",
            "Content-Type": "application/json",
        },
        json={
            "model": MODEL,
            "messages": [{"role": "user", "content": PROMPT.format(text=text)}],
            "temperature": 0.1,
        },
        timeout=timeout,
    )
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"]


def parse_condition(text):
    """把一句话解析成查询条件字典"""
    raw = call_llm(text)
    raw = re.sub(r"^```(?:json)?|```$", "", raw.strip(), flags=re.M).strip()
    m = re.search(r"\{.*\}", raw, re.S)
    if not m:
        raise ValueError(f"模型没返回 JSON：{raw[:200]}")
    return json.loads(m.group(0))