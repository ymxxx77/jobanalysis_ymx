# -*- coding: utf-8 -*-
"""clean_data.py —— 数据清洗：jobs_raw.csv -> jobs_clean.csv"""
import pandas as pd

RAW = "jobs_raw.csv"
OUT = "jobs_clean.csv"

pd.set_option("display.unicode.east_asian_width", True)
pd.set_option("display.width", 180)

df = pd.read_csv(RAW, encoding="utf-8-sig")
n0 = len(df)
print(f"读入 {n0} 行，{df.shape[1]} 列\n")

df["salary_avg_k"] = pd.to_numeric(df["salary_avg_k"], errors="coerce")
df["salary_min_k"] = pd.to_numeric(df["salary_min_k"], errors="coerce")
df["salary_max_k"] = pd.to_numeric(df["salary_max_k"], errors="coerce")

# ---------- 1. 删掉接口不返回的全空列 ----------
empty_cols = [c for c in ("job_summary", "welfare", "financing_stage")
              if c in df.columns and df[c].isna().all()]
df = df.drop(columns=empty_cols)
print(f"[1] 删除全空列：{empty_cols}")

# ---------- 2. 剔除薪资异常 ----------
bad = df["salary_avg_k"].notna() & ~df["salary_avg_k"].between(1, 100)
print(f"[2] 剔除薪资异常 {bad.sum()} 条：")
if bad.any():
    print(df.loc[bad, ["job_name", "salary_raw", "salary_avg_k"]].to_string(index=False))
df = df[~bad]

# ---------- 3. 统一"不限" ----------
df["education"] = df["education"].replace({"学历不限": "不限"})
df["experience"] = df["experience"].replace({"经验不限": "不限"})
print("[3] 学历不限/经验不限 -> 不限")

# ---------- 4. 技能列：清掉空竖线 + 统计个数 ----------
df["skills"] = df["skills"].fillna("").astype(str)
df["skills"] = df["skills"].apply(
    lambda s: "|".join(x for x in s.split("|") if x.strip())
)
df["skill_count"] = df["skills"].apply(lambda s: 0 if not s else len(s.split("|")))
print(f"[4] 每个岗位平均 {df['skill_count'].mean():.1f} 个技能"
      f"，{int((df['skill_count'] == 0).sum())} 条没有技能标签")

# ---------- 5. 城市兜底 ----------
df["city"] = df["city"].fillna("未知")

# ---------- 6. 去重 + 保存 ----------
df = df.drop_duplicates(subset=["job_id"])
df.to_csv(OUT, index=False, encoding="utf-8-sig")
print(f"\n[6] 保存 {len(df)} 行 -> {OUT}（清洗前 {n0} 行，减少 {n0 - len(df)} 行）")

# ---------- 7. 清洗后概览（报告里直接用） ----------
print("\n===== 清洗后概览（报告素材）=====")
print(f"岗位总数      : {len(df)}")
print(f"覆盖公司      : {df['company'].nunique()} 家")
print(f"覆盖城市      : {df['city'].nunique()} 个")
print(f"薪资有效      : {df['salary_avg_k'].notna().sum()} 条"
      f"（面议 {df['salary_avg_k'].isna().sum()} 条）")
print(f"平均月薪      : {df['salary_avg_k'].mean():.1f}K")
print(f"中位月薪      : {df['salary_avg_k'].median():.1f}K")