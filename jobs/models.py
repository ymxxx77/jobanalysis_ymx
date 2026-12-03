from django.db import models


class Job(models.Model):
    """一条招聘岗位"""

    keyword = models.CharField(max_length=50, verbose_name="搜索关键词")
    job_id = models.CharField(max_length=64, unique=True, verbose_name="职位编号")
    job_name = models.CharField(max_length=200, verbose_name="岗位名称")
    company = models.CharField(max_length=200, verbose_name="公司")

    city = models.CharField(max_length=50, db_index=True, verbose_name="城市")
    district = models.CharField(max_length=50, blank=True, default="", verbose_name="区县")
    street = models.CharField(max_length=200, blank=True, default="", verbose_name="地址")

    salary_raw = models.CharField(max_length=50, blank=True, default="", verbose_name="薪资原文")
    salary_min = models.FloatField(null=True, blank=True, verbose_name="最低月薪K")
    salary_max = models.FloatField(null=True, blank=True, verbose_name="最高月薪K")
    salary_avg = models.FloatField(null=True, blank=True, db_index=True, verbose_name="平均月薪K")

    experience = models.CharField(max_length=30, blank=True, default="", verbose_name="经验")
    education = models.CharField(max_length=30, blank=True, default="", verbose_name="学历")
    company_size = models.CharField(max_length=50, blank=True, default="", verbose_name="公司规模")
    company_type = models.CharField(max_length=50, blank=True, default="", verbose_name="公司性质")
    industry = models.CharField(max_length=100, blank=True, default="", verbose_name="行业")

    skills = models.CharField(max_length=500, blank=True, default="", verbose_name="技能标签")
    skill_count = models.IntegerField(default=0, verbose_name="技能数量")

    publish_time = models.CharField(max_length=50, blank=True, default="", verbose_name="发布时间")
    job_url = models.CharField(max_length=500, blank=True, default="", verbose_name="详情链接")

    class Meta:
        verbose_name = "岗位"
        verbose_name_plural = "岗位"
        indexes = [
            models.Index(fields=["city", "salary_avg"]),
            models.Index(fields=["education"]),
            models.Index(fields=["experience"]),
        ]

    def __str__(self):
        return f"{self.job_name} - {self.company}"
