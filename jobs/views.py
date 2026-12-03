from django.db.models import Avg, Count, Q
from django.http import JsonResponse
from django.shortcuts import render

from .models import Job
from .services.ai import parse_condition


def summary(request):
    """顶部指标卡：总数、公司数、城市数、平均/中位薪资"""
    qs = Job.objects.all()
    with_salary = qs.exclude(salary_avg__isnull=True)

    vals = sorted(with_salary.values_list("salary_avg", flat=True))
    if vals:
        n = len(vals)
        median = vals[n // 2] if n % 2 else (vals[n // 2 - 1] + vals[n // 2]) / 2
    else:
        median = 0

    return JsonResponse({
        "total": qs.count(),
        "companies": qs.values("company").distinct().count(),
        "cities": qs.values("city").distinct().count(),
        "salary_count": with_salary.count(),
        "avg_salary": round(with_salary.aggregate(v=Avg("salary_avg"))["v"] or 0, 1),
        "median_salary": round(median, 1),
    })


def city(request):
    """城市岗位数 TOP10"""
    rows = (Job.objects.values("city")
            .annotate(count=Count("id"))
            .order_by("-count")[:10])
    return JsonResponse({
        "labels": [r["city"] for r in rows],
        "values": [r["count"] for r in rows],
    })


def salary(request):
    """薪资区间分布（面议的不算）"""
    vals = list(Job.objects.exclude(salary_avg__isnull=True)
                .values_list("salary_avg", flat=True))
    bins = [(0, 5), (5, 10), (10, 15), (15, 20), (20, 25),
            (25, 30), (30, 40), (40, 60), (60, 999)]
    labels, counts = [], []
    for lo, hi in bins:
        labels.append(f"{lo}-{hi}K" if hi < 999 else f"{lo}K以上")
        counts.append(sum(1 for v in vals if lo <= v < hi))
    return JsonResponse({"labels": labels, "values": counts})


def education(request):
    """学历要求占比"""
    rows = (Job.objects.values("education")
            .annotate(count=Count("id")).order_by("-count"))
    return JsonResponse({
        "labels": [r["education"] or "未知" for r in rows],
        "values": [r["count"] for r in rows],
    })


def experience(request):
    """经验要求分布 + 各经验段的平均薪资"""
    order = ["不限", "1年以下", "1-3年", "3-5年", "5-10年", "10年以上"]
    rows = (Job.objects.values("experience")
            .annotate(count=Count("id"), avg_salary=Avg("salary_avg")))
    items = [{
        "name": r["experience"] or "未知",
        "count": r["count"],
        "avg_salary": round(r["avg_salary"], 1) if r["avg_salary"] else 0,
    } for r in rows]
    items.sort(key=lambda x: order.index(x["name"]) if x["name"] in order else 99)
    return JsonResponse({
        "labels": [i["name"] for i in items],
        "counts": [i["count"] for i in items],
        "avg_salary": [i["avg_salary"] for i in items],
    })


def skills(request):
    """技能标签 TOP N（?n=20 可调）"""
    top_n = int(request.GET.get("n", 20))
    counter = {}
    for s in Job.objects.exclude(skills="").values_list("skills", flat=True):
        for tag in s.split("|"):
            tag = tag.strip()
            if not tag or len(tag) > 12:      # 过滤长句软技能
                continue
            counter[tag] = counter.get(tag, 0) + 1
    top = sorted(counter.items(), key=lambda x: -x[1])[:top_n]
    return JsonResponse({
        "labels": [k for k, _ in top],
        "values": [v for _, v in top],
    })


def company(request):
    """公司性质：数量 + 平均薪资"""
    rows = (Job.objects.exclude(company_type="")
            .values("company_type")
            .annotate(count=Count("id"), avg_salary=Avg("salary_avg"))
            .order_by("-count")[:8])
    return JsonResponse({
        "labels": [r["company_type"] for r in rows],
        "counts": [r["count"] for r in rows],
        "avg_salary": [round(r["avg_salary"], 1) if r["avg_salary"] else 0
                       for r in rows],
    })

def dashboard(request):
    return render(request, "dashboard.html")

def ai_page(request):
    return render(request, "ai.html")


def ai_query(request):
    text = (request.GET.get("q") or "").strip()
    if not text:
        return JsonResponse({"error": "请输入一句话"}, status=400)

    try:
        cond = parse_condition(text)
    except Exception as e:
        return JsonResponse({"error": f"解析失败：{e}"}, status=500)

    qs = Job.objects.all()
    city = cond.get("city")
    keyword = cond.get("keyword")
    education = cond.get("education")
    experience = cond.get("experience")
    min_salary = cond.get("min_salary")

    if city:
        qs = qs.filter(city__contains=city)
    if keyword:
        qs = qs.filter(Q(job_name__icontains=keyword) |
                       Q(skills__icontains=keyword))
    if education:
        qs = qs.filter(education__contains=education)
    if experience:
        qs = qs.filter(experience=experience)
    if isinstance(min_salary, (int, float)):
        qs = qs.filter(salary_avg__gte=min_salary)

    total = qs.count()
    avg = qs.exclude(salary_avg__isnull=True).aggregate(v=Avg("salary_avg"))["v"]

    items = list(qs.order_by("-salary_avg")[:10].values(
        "job_name", "company", "city", "salary_raw",
        "education", "experience", "job_url",
    ))

    return JsonResponse({
        "condition": cond,
        "total": total,
        "avg_salary": round(avg, 1) if avg else None,
        "items": items,
    })