import csv
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand

from jobs.models import Job


def num(v):
    """空字符串 -> None，否则转 float"""
    v = (v or "").strip()
    if not v:
        return None
    try:
        return float(v)
    except ValueError:
        return None


class Command(BaseCommand):
    help = "从 jobs_clean.csv 导入岗位数据"

    def add_arguments(self, parser):
        parser.add_argument(
            "--file", default="jobs_clean.csv",
            help="CSV 文件名（相对项目根目录）",
        )

    def handle(self, *args, **options):
        path = Path(settings.BASE_DIR) / options["file"]
        if not path.exists():
            self.stderr.write(f"❌ 找不到文件：{path}")
            return

        with open(path, encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
        self.stdout.write(f"读到 {len(rows)} 行")

        # 先清空，保证可以反复导入不会重复
        Job.objects.all().delete()
        self.stdout.write("已清空旧数据")

        batch = []
        for r in rows:
            batch.append(Job(
                keyword=r.get("keyword") or "",
                job_id=r.get("job_id") or "",
                job_name=r.get("job_name") or "",
                company=r.get("company") or "",
                city=r.get("city") or "",
                district=r.get("district") or "",
                street=r.get("street") or "",
                salary_raw=r.get("salary_raw") or "",
                salary_min=num(r.get("salary_min_k")),
                salary_max=num(r.get("salary_max_k")),
                salary_avg=num(r.get("salary_avg_k")),
                experience=r.get("experience") or "",
                education=r.get("education") or "",
                company_size=r.get("company_size") or "",
                company_type=r.get("company_type") or "",
                industry=r.get("industry") or "",
                skills=r.get("skills") or "",
                skill_count=int(num(r.get("skill_count")) or 0),
                publish_time=r.get("publish_time") or "",
                job_url=r.get("job_url") or "",
            ))
            if len(batch) >= 500:
                Job.objects.bulk_create(batch, ignore_conflicts=True)
                batch = []

        if batch:
            Job.objects.bulk_create(batch, ignore_conflicts=True)

        self.stdout.write(self.style.SUCCESS(
            f"✅ 导入完成，当前共 {Job.objects.count()} 条"
        ))