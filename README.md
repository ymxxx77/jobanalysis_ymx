# 计算机岗位招聘数据可视化系统

基于 Python + Django + ECharts 的招聘数据分析平台，课程设计项目。

## 功能

- **数据采集**：对接招聘平台岗位接口，20 个关键词循环采集，支持翻页、重试、断点续爬
- **数据清洗**：薪资文本结构化（`1.5-2.5万·13薪` → `15~25K`）、缺失值/异常值/重复值处理
- **数据存储**：Django ORM + SQLite，20 字段，4 个高频字段建索引
- **数据可视化**：ECharts 深色大屏，6 张图表 + 5 个指标卡
- **AI 查询**：接入智谱 GLM-4-Flash，支持自然语言查询岗位

## 技术栈

| 类别 | 技术 |
|---|---|
| 语言 | Python 3.14 |
| 后端框架 | Django 6.1 |
| 数据处理 | pandas 3.1、requests 2.34 |
| 数据库 | SQLite |
| 前端可视化 | ECharts 5.5 |
| AI 服务 | 智谱 GLM-4-Flash |

## 项目结构
job_analysis/ ├── spider.py 数据采集 ├── clean_data.py 数据清洗 ├── check_data.py 数据体检 ├── jobs_clean.csv 清洗后数据（1160 条） ├── jobvis/ Django 配置 ├── jobs/ 业务应用（模型、视图、AI 服务） ├── templates/ 页面模板 └── static/ 静态资源


## 快速开始

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 建表
python manage.py migrate

# 3. 导入数据
python manage.py import_jobs

# 4. 启动
python manage.py runserver
