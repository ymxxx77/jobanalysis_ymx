# -*- coding: utf-8 -*-
"""inspect.py —— 数据体检：先看清楚数据长什么样，再决定怎么洗"""
import pandas as pd

pd.set_option("display.unicode.east_asian_width", True)
pd.set_option("display.max_columns", 50)
pd.set_option("display.width", 200)
pd.set_option("display.max_colwidth", 40)

df = pd.read_csv("jobs_raw.csv", encoding="utf-8-sig")

print("=" * 60)
print(f"行数：{len(df)}    列数：{df.shape[1]}")
print("=" * 60)

print("\n【1】有空值的列（缺失数量从高到低）")
miss = df.isna().sum()
miss = miss[miss > 0].sort_values(ascending=False)
print(miss if len(miss) else "  没有空值")

print("\n【2】薪资三列概览（单位：K = 千元/月）")
print(df[["salary_min_k", "salary_max_k", "salary_avg_k"]].describe().round(1))

print("\n【3】薪资没解析出来的有多少")
bad = df["salary_avg_k"].isna()
print(f"  {bad.sum()} 条 / 共 {len(df)} 条（{bad.mean() * 100:.1f}%）")
print("  这些岗位的 salary_raw 原文：")
print("  ", list(df.loc[bad, "salary_raw"].dropna().unique())[:15])

print("\n【4】城市 TOP 10")
print(df["city"].value_counts().head(10))

print("\n【5】学历分布")
print(df["education"].value_counts())

print("\n【6】经验分布")
print(df["experience"].value_counts())

print("\n【7】技能列长这样（前 5 条）")
for s in df["skills"].dropna().head(5):
    print("  ", s)

print("\n【8】薪资离谱的（月薪 >100K 或 <1K）")
odd = df[(df["salary_avg_k"] > 100) | (df["salary_avg_k"] < 1)]
print(f"  共 {len(odd)} 条")
if len(odd):
    print(odd[["job_name", "salary_raw", "salary_avg_k"]].head(10).to_string(index=False))