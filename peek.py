# -*- coding: utf-8 -*-
"""peek.py —— 看一眼 skills 相关字段的原始结构"""
import json

import spider  # 复用 spider.py 里的 CURL 和请求函数

session, endpoint, params, body = spider.make_client()
jobs, is_end, count = spider.fetch_page(session, endpoint, params, body, "Python", 1)

raw = jobs[0]
for key in ("skillLabel", "showSkillTags", "jobSkillTags", "welfareLabel", "propertyName"):
    print(f"\n--- {key} ---")
    print(json.dumps(raw.get(key), ensure_ascii=False)[:400])