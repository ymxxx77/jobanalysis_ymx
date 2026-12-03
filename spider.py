# -*- coding: utf-8 -*-
"""
智联招聘 · 计算机岗位采集
用法：
    1. 把 probe.py 里那段 CURL 原样粘到下面 CURL
    2. 先 QUICK_TEST = True 小规模试跑
    3. 通过后改 False，正式跑
"""
import csv
import json
import os
import random
import re
import time
import uuid
from urllib.parse import parse_qsl, urlsplit, urlunsplit

import requests

# ==================== 配置 ====================

CURL = r"""
curl --url 'https://fe-api.zhaopin.com/c/i/search/positions?platform=13&version=0.0.0&_v=0.98418135&x-zp-page-request-id=efdb434660ca4d699e18809e4e31bc75-1794281734548-332560&x-zp-client-id=22175693-a260-404f-8d9a-77f6bd2f6a15' \
  -H 'accept: application/json, text/plain, */*' \
  -H 'accept-language: zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6' \
  -H 'content-type: application/json' \
  -b 'x-zp-client-id=22175693-a260-404f-8d9a-77f6bd2f6a15; sajssdk_2015_cross_new_user=1; sensorsdata2015jssdkchannel=%7B%22prop%22%3A%7B%22_sa_channel_landing_url%22%3A%22%22%7D%7D; Hm_lvt_7fa4effa4233f03d11c7e2c710749600=1794281230; HMACCOUNT=9C23CF9B0331F80D; x-zp-device-sn=b0bc4983d74f4f79a24317a32a7d311e; LastCity=%E5%AE%9C%E5%AE%BE; LastCity%5Fid=813; zp_passport_deepknow_sessionId=3faf9802s19e4c4c2782c8a1b6c3d246606e; at=ecc41d0b6b874e0db68f9b50bf519085; rt=97de12f4434447f0954809e1bd6a8ad2; sensorsdata2015jssdkcross=%7B%22distinct_id%22%3A%221269404108%22%2C%22first_id%22%3A%221a1c37ecf3b26bb-0b02ab3a8116af8-4c657b58-1821369-1a1c37ecf3c2546%22%2C%22props%22%3A%7B%22%24latest_traffic_source_type%22%3A%22%E7%9B%B4%E6%8E%A5%E6%B5%81%E9%87%8F%22%2C%22%24latest_search_keyword%22%3A%22%E6%9C%AA%E5%8F%96%E5%88%B0%E5%80%BC_%E7%9B%B4%E6%8E%A5%E6%89%93%E5%BC%80%22%2C%22%24latest_referrer%22%3A%22%22%7D%2C%22identities%22%3A%22eyIkaWRlbnRpdHlfY29va2llX2lkIjoiMWExYzM3ZWNmM2IyNmJiLTBiMDJhYjNhODExNmFmOC00YzY1N2I1OC0xODIxMzY5LTFhMWMzN2VjZjNjMjU0NiIsIiRpZGVudGl0eV9sb2dpbl9pZCI6IjEyNjk0MDQxMDgifQ%3D%3D%22%2C%22history_login_id%22%3A%7B%22name%22%3A%22%24identity_login_id%22%2C%22value%22%3A%221269404108%22%7D%2C%22%24device_id%22%3A%221a1c37ecf3b26bb-0b02ab3a8116af8-4c657b58-1821369-1a1c37ecf3c2546%22%7D; c_user_id=1269404108; ZP_OLD_FLAG=false; ZL_REPORT_GLOBAL={%22/resume/new%22:{%22actionid%22:%224ddf8464-908b-4ad3-a8d4-dd22634f78c1%22%2C%22funczone%22:%22addrsm_ok_rcm%22}}; sts_deviceid=1a1c38611aed72-09c06bab2b4266-4c657b58-1821369-1a1c38611af2e71; sts_sg=1; sts_evtseq=1; sts_sid=1a1c3861527ec0-05f4aad31baac98-4c657b58-1821369-1a1c38615282a9e; sts_chnlsid=Unknown; zp_src_url=https%3A%2F%2Fwww.zhaopin.com%2F; Hm_lpvt_7fa4effa4233f03d11c7e2c710749600=1794281736' \
  -H 'origin: https://www.zhaopin.com' \
  -H 'priority: u=1, i' \
  -H 'referer: https://www.zhaopin.com/' \
  -H 'sec-ch-ua: "Not-A.Brand";v="99", "Microsoft Edge";v="157", "Chromium";v="157"' \
  -H 'sec-ch-ua-mobile: ?0' \
  -H 'sec-ch-ua-platform: "Windows"' \
  -H 'sec-fetch-dest: empty' \
  -H 'sec-fetch-mode: cors' \
  -H 'sec-fetch-site: same-site' \
  -H 'user-agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/157.0.0.0 Safari/537.36 Edg/157.0.0.0' \
  -H 'x-zp-action-id: 8fdd9b29-c576-4d50-bebf-378e0f9fe8f7' \
  -H 'x-zp-business-system: 1' \
  -H 'x-zp-page-code: 0' \
  -H 'x-zp-platform: 13' \
  --data-raw '{"S_SOU_FULL_INDEX":"python","S_SOU_WORK_CITY":"489","order":0,"actionid":"8fdd9b29-c576-4d50-bebf-378e0f9fe8f7","pageSize":20,"pageIndex":1,"at":"ecc41d0b6b874e0db68f9b50bf519085","rt":"97de12f4434447f0954809e1bd6a8ad2","eventScenario":"pcSearchedSouSearch","anonymous":0,"clickFilterBlackCompany":false,"platform":13,"version":"0.0.0","sortType":"DEFAULT"}'
"""

KEYWORDS = [
    "Python", "Java", "C++", "C#", "Go",
    "前端", "后端", "全栈", "算法工程师", "数据分析",
    "大数据", "人工智能", "机器学习", "软件测试", "运维",
    "网络安全", "嵌入式", "Android", "iOS", "游戏开发",
]

CITY_ID = "489"        # 489=全国（每条数据自带城市，够用了）
PAGE_SIZE = 20         # 实测可用值
MAX_PAGES = 25         # 每个关键词最多翻 25 页 = 500 条
TOTAL_LIMIT = 6000     # 总量上限，够了就停
MIN_DELAY, MAX_DELAY = 1.2, 2.5

QUICK_TEST = False      # ← 先 True 试跑（2 个词 × 2 页），通了再改 False

OUTPUT_FILE = "jobs_raw.csv"
TEST_FILE = "jobs_test.csv"

FIELDS = [
    "keyword", "job_id", "job_name", "company", "city", "district", "street",
    "salary_raw", "salary_min_k", "salary_max_k", "salary_avg_k",
    "experience", "education", "company_size", "company_type",
    "industry", "financing_stage", "skills", "welfare",
    "publish_time", "job_summary", "job_url", "crawl_time",
]


# ==================== cURL 解析 ====================

def parse_curl(raw):
    s = re.sub(r"\\\r?\n", " ", raw.strip())
    s = re.sub(r"\^\r?\n", " ", s)
    s = re.sub(r"\s+", " ", s).strip()

    m = re.search(r"curl\s+(?:'([^']+)'|\"([^\"]+)\")", s)
    url = (m.group(1) or m.group(2)) if m else None
    if not url:
        m = re.search(r"https?://\S+", s)
        url = m.group(0).strip("'\"") if m else None

    headers = {}
    for _, content in re.findall(r"-H\s+(['\"])(.*?)\1", s):
        if ":" in content:
            k, v = content.split(":", 1)
            headers[k.strip()] = v.strip()

    body = None
    m = (re.search(r"--data-raw\s+(['\"])(.*?)\1", s)
         or re.search(r"--data\s+(['\"])(.*?)\1", s)
         or re.search(r"(?<![\w-])-d\s+(['\"])(.*?)\1", s))
    if m:
        body = m.group(2)

    m = re.search(r"(?:-b|--cookie)\s+(['\"])(.*?)\1", s)
    return url, headers, body, (m.group(2) if m else None)


# ==================== 薪资解析 ====================

def parse_salary(text):
    """'1.1-1.5万' -> (11.0, 15.0, 13.0)；无法解析返回 (None, None, None)"""
    if not text:
        return None, None, None
    t = str(text).replace(" ", "").replace("\u3000", "")
    if "面议" in t:
        return None, None, None

    core = t.split("·")[0]
    core = re.sub(r"\d+\s*薪.*$", "", core)
    tokens = re.findall(r"(\d+(?:\.\d+)?)([万千kK]?)", core)
    if not tokens:
        return None, None, None

    units = [u for _, u in tokens if u]
    default_unit = units[0] if units else ""
    scale = {"万": 10000.0, "千": 1000.0, "k": 1000.0, "K": 1000.0, "": 1.0}
    vals = [float(n) * scale.get(u or default_unit, 1.0) for n, u in tokens[:2]]

    if "天" in t:
        vals = [v * 21.75 for v in vals]
    elif "时" in t:
        vals = [v * 8 * 21.75 for v in vals]
    elif "年" in t and "薪" not in t:
        vals = [v / 12.0 for v in vals]

    lo, hi = min(vals) / 1000.0, max(vals) / 1000.0
    return round(lo, 1), round(hi, 1), round((lo + hi) / 2, 1)


# ==================== 字段提取 ====================

def as_text(v):
    if v is None:
        return ""
    if isinstance(v, list):
        parts = [as_text(x) for x in v]
        return "|".join(p for p in parts if p)
    if isinstance(v, dict):
        return str(v.get("name") or v.get("value") or v.get("tag") or "")
    return str(v)


def parse_job(raw, keyword):
    card = {}
    cj = raw.get("cardCustomJson")
    if cj:
        try:
            card = json.loads(cj) if isinstance(cj, str) else (cj or {})
        except Exception:
            card = {}

    salary_raw = (raw.get("salary60") or raw.get("salaryReal")
                  or card.get("salary60") or "")
    lo, hi, avg = parse_salary(salary_raw)

    return {
        "keyword": keyword,
        "job_id": as_text(raw.get("number") or raw.get("jobId")),
        "job_name": as_text(raw.get("name")),
        "company": as_text(raw.get("companyName") or card.get("companyName")),
        "city": as_text(raw.get("workCity")),
        "district": as_text(raw.get("cityDistrict")),
        "street": as_text(raw.get("streetName") or card.get("address")),
        "salary_raw": salary_raw,
        "salary_min_k": lo,
        "salary_max_k": hi,
        "salary_avg_k": avg,
        "experience": as_text(raw.get("workingExp")),
        "education": as_text(raw.get("education")),
        "company_size": as_text(raw.get("companySize")),
        "company_type": as_text(raw.get("propertyName")),
        "industry": as_text(raw.get("industryName")),
        "financing_stage": as_text(raw.get("financingStage")),
        "skills": as_text(raw.get("jobSkillTags") or raw.get("skillLabel")),
        "welfare": as_text(raw.get("welfareLabel")),
        "publish_time": as_text(raw.get("publishTime") or raw.get("firstPublishTime")),
        "job_summary": as_text(raw.get("jobSummary"))[:300],
        "job_url": as_text(raw.get("positionURL") or raw.get("positionUrl")),
        "crawl_time": time.strftime("%Y-%m-%d %H:%M:%S"),
    }


# ==================== CSV ====================

def load_seen(path):
    seen = set()
    if not os.path.exists(path):
        return seen
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            if row.get("job_id"):
                seen.add(row["job_id"])
    return seen


def append_csv(rows, path):
    if not rows:
        return
    exists = os.path.exists(path)
    with open(path, "a", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        if not exists:
            w.writeheader()
        w.writerows(rows)


# ==================== 请求 ====================

def hex32():
    return "".join(random.choices("0123456789abcdef", k=32))


def make_client():
    url, headers, body_raw, cookie = parse_curl(CURL)
    if not url:
        raise SystemExit("❌ CURL 没粘好，检查 probe.py 里能不能跑通")

    p = urlsplit(url)
    base_params = dict(parse_qsl(p.query))
    endpoint = urlunsplit((p.scheme, p.netloc, p.path, "", ""))
    base_body = json.loads(body_raw) if body_raw else {}
    if not base_body:
        raise SystemExit("❌ CURL 里没有请求体，可能复制错了请求")

    headers = dict(headers)
    if cookie and not any(k.lower() == "cookie" for k in headers):
        headers["Cookie"] = cookie

    session = requests.Session()
    session.headers.update(headers)
    return session, endpoint, base_params, base_body


def fetch_page(session, endpoint, base_params, base_body, keyword, page):
    params = dict(base_params)
    params["_v"] = f"0.{random.randint(10000000, 99999999)}"
    params["x-zp-page-request-id"] = (
        f"{hex32()}-{int(time.time() * 1000)}-{random.randint(100000, 999999)}"
    )

    body = dict(base_body)
    body["S_SOU_FULL_INDEX"] = keyword
    body["S_SOU_WORK_CITY"] = CITY_ID
    body["pageIndex"] = page
    body["pageSize"] = PAGE_SIZE
    for k in ("actionid", "at", "rt"):
        if k in body:
            body[k] = str(uuid.uuid4()) if k == "actionid" else hex32()

    resp = session.post(endpoint, params=params,
                        data=json.dumps(body, ensure_ascii=False), timeout=20)
    if resp.status_code in (401, 403):
        raise RuntimeError(f"HTTP {resp.status_code}：cURL 过期了，重新抓一次")
    resp.raise_for_status()

    block = (resp.json().get("data") or {})
    jobs = block.get("list") or []
    return jobs, block.get("isEndPage"), block.get("count")


# ==================== 主流程 ====================

def main():
    session, endpoint, base_params, base_body = make_client()

    keywords = KEYWORDS[:2] if QUICK_TEST else KEYWORDS
    max_pages = 2 if QUICK_TEST else MAX_PAGES
    out = TEST_FILE if QUICK_TEST else OUTPUT_FILE

    print(f"接口   : {endpoint}")
    print(f"模式   : {'快速试跑' if QUICK_TEST else '正式采集'}")
    print(f"关键词 : {len(keywords)} 个 × 最多 {max_pages} 页")
    print(f"输出   : {out}\n")

    seen = load_seen(out)
    if seen:
        print(f"断点续爬，已有 {len(seen)} 条\n")

    total = 0
    try:
        for kw in keywords:
            if total >= TOTAL_LIMIT:
                break
            print(f"===== {kw} =====")
            for page in range(1, max_pages + 1):
                try:
                    jobs, is_end, count = fetch_page(
                        session, endpoint, base_params, base_body, kw, page)
                except Exception as e:
                    print(f"  x 第{page}页失败：{e}")
                    time.sleep(5)
                    break

                if not jobs:
                    print(f"  p{page} 空页，换下一个关键词")
                    break

                fresh = []
                for raw in jobs:
                    rec = parse_job(raw, kw)
                    key = rec["job_id"] or f'{rec["job_name"]}|{rec["company"]}'
                    if key in seen:
                        continue
                    seen.add(key)
                    fresh.append(rec)

                append_csv(fresh, out)
                total += len(fresh)
                print(f"  p{page} +{len(fresh)}  累计 {total}  （该词共 {count} 条）")

                if is_end:
                    print("  到底了")
                    break
                if total >= TOTAL_LIMIT:
                    break
                time.sleep(random.uniform(MIN_DELAY, MAX_DELAY))
    except KeyboardInterrupt:
        print("\n手动中断，已保存的数据都在", out)

    print(f"\n完成：新增 {total} 条 -> {out}")
    if QUICK_TEST:
        print("检查上面几行没问题，就把 QUICK_TEST 改成 False 正式跑。")


if __name__ == "__main__":
    main()