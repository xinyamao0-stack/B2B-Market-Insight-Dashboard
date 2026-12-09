# 功率半导体相关招投标样本分析

*An exploratory analysis of public procurement notices related to power semiconductors, using Python, SQLite, and Tableau.*

## 项目简介

以中国政府采购网的公开中标公告为数据来源，使用功率器件、IGBT、SiC、GaN 等关键词检索公告。项目通过 Python 采集和清洗数据，使用 SQLite 按月统计去重公告数，并用 Tableau 展示检索样本的变化。针对金额靠前的公告，回查原文，核对金额属于项目总价、标包金额还是单项报价，以及采购内容是否与功率器件直接相关。

## Tableau 看板

主图展示每月去重公告数。同一链接即使对应多个标包或明细行，在同一个月也只计为一条公告。
<img width="1122" height="584" alt="功率器件相关中标市场考察_edit" src="https://github.com/user-attachments/assets/f4aaa37a-0fe3-48f2-92fe-fb34a19695b4" />


## 数据与方法

- **采集** 使用 Python 和 Selenium 提取公告标题、发布时间、采购人、供应商、披露金额及原公告链接。
- **清洗** 保留金额原文与解析状态，将带明确单位的金额统一换算为元。例如，`378.0800000（万元）` 转换为 `3,780,800.00 元`。用新版采集产生的 13 行记录验证金额解析，13 行均通过，对应 10 个不同公告链接。
- **SQL 分析** 使用历史批次进行月度分析。原始 CSV 含 221 行，覆盖 178 个不同公告链接。将发布时间转换为 `YYYY-MM` 后，用 `COUNT(DISTINCT 链接)` 统计每月公告数。

```sql
SELECT
    发布月份 AS 月份,
    COUNT(DISTINCT 链接) AS 去重公告数
FROM bids
WHERE 发布月份 IS NOT NULL
  AND 链接 IS NOT NULL
GROUP BY 发布月份
ORDER BY 发布月份;
```

## 分析发现

2026 年 9 月的检索样本有 **28 条**去重公告，10 月有 **82 条**。回查 10 月金额靠前的五条公告，发现其中包括卫星整套系统、医用耗材和教学设备等采购。五条记录的金额均可与公告原文对应，但部分金额覆盖整套系统或整个标包，无法从公告中单独归属到功率器件。

因此，看板以**月度去重公告数**作为主指标。金额图用于观察检索样本，解读时需结合采购范围和金额口径。项目只覆盖单一平台的关键词检索样本，各月公告数也可能受到关键词设置和采集页数限制的影响。

## 技术栈

Python · Selenium · Pandas · SQLite · Tableau
