# -*- coding: utf-8 -*-
"""probe.py —— 接口探针：先确认能不能拿到数据，再谈爬多少"""
import json
import re
import requests

# ↓↓↓↓↓↓  把 Copy as cURL 的内容整段粘到这里  ↓↓↓↓↓↓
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
# ↑↑↑↑↑↑  粘贴结束  ↑↑↑↑↑↑


def parse_curl(raw):
    """把 cURL 文本拆成 (url, headers, body, cookie)"""
    s = re.sub(r"\\\r?\n", " ", raw.strip())     # bash 续行
    s = re.sub(r"\^\r?\n", " ", s)               # cmd 续行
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
    cookie = m.group(2) if m else None

    return url, headers, body, cookie


def main():
    url, headers, body, cookie = parse_curl(CURL)
    if not url:
        print("❌ 没解析出 URL，检查 cURL 是否粘完整")
        return

    print("URL   :", url[:110])
    print("头部  :", ", ".join(headers.keys()))
    print("Body  :", (body or "")[:180])
    print("Cookie:", (cookie or "无")[:50], "...")
    print("-" * 60)

    if cookie and "cookie" not in {k.lower() for k in headers}:
        headers["Cookie"] = cookie

    method = "POST" if body else "GET"
    resp = requests.request(method, url, headers=headers, data=body, timeout=20)

    print("状态码:", resp.status_code)
    print("返回前 600 字:\n", resp.text[:600])
    print("-" * 60)

    try:
        j = resp.json()
    except Exception:
        print("❌ 返回的不是 JSON —— 多半被重定向到验证页/登录页了")
        return

    block = j.get("data") or {}
    jobs = block.get("list") or block.get("results") or []
    print(f"✅ 解析到 {len(jobs)} 条岗位")
    if jobs:
        print("\n全部字段名（共 %d 个）：" % len(jobs[0]))
        print(sorted(jobs[0].keys()))


if __name__ == "__main__":
    main()