"""Clean a scraper CSV and report announcement-level coverage."""
import argparse
import re
import unicodedata
from decimal import Decimal
from pathlib import Path

import pandas as pd

UNIT_SCALE = {"元": 1, "千元": 1000, "万元": 10000, "万": 10000,
              "百万元": 1000000, "亿元": 100000000, "亿": 100000000}
UNIT = "|".join(UNIT_SCALE)
AMOUNT = re.compile(
    rf"(?:(?:总价|中标金额|成交金额|中标\(成交\)金额):)?"
    rf"(?:人民币)?¥?(?P<amount>(?:[0-9]{{1,3}}(?:,[0-9]{{3}})+|[0-9]+)(?:\.[0-9]+)?)"
    rf"(?:(?P<unit>{UNIT})|\((?P<parenthesized_unit>{UNIT})\))"
    r"(?:\((?:人民币)?[零〇壹贰叁肆伍陆柒捌玖拾佰仟万亿圆元角分整正]+\))?"
)


def parse_amount(value):
    normalized = re.sub(r"\s+", "", unicodedata.normalize("NFKC", str(value)))
    match = AMOUNT.fullmatch(normalized)
    if match is None:
        return None
    unit = match["unit"] or match["parenthesized_unit"]
    amount = Decimal(match["amount"].replace(",", ""))
    return (amount * UNIT_SCALE[unit]).quantize(Decimal("0.01"))


def clean(source, destination):
    records = pd.read_csv(source, dtype=str, encoding="utf-8-sig", keep_default_na=False)
    required = {"链接", "搜索关键词", "中标金额", "公告总中标金额"}
    if missing := required.difference(records.columns):
        raise ValueError(f"缺少字段：{', '.join(sorted(missing))}。请使用更新后的采集脚本输出。")

    records = records.loc[records["链接"].str.strip().ne("")].copy()
    matches = records[["链接", "搜索关键词"]].drop_duplicates()
    details = records.drop(columns="搜索关键词").drop_duplicates().copy()
    for column in ("中标金额", "公告总中标金额"):
        details[f"{column}_元"] = details[column].map(parse_amount)
        status = details[column].str.strip().ne("").map({True: "待核验", False: "缺失"})
        details[f"{column}_解析状态"] = status.mask(details[f"{column}_元"].notna(), "已解析")

    totals = details.dropna(subset=["公告总中标金额_元"])
    totals = totals[["链接", "公告总中标金额_元"]].drop_duplicates()
    conflicts = totals["链接"].duplicated(keep=False)
    verified = totals.loc[~conflicts]
    destination.mkdir(parents=True, exist_ok=True)
    details.to_csv(destination / "details.csv", index=False, encoding="utf-8-sig")
    matches.to_csv(destination / "keyword_matches.csv", index=False, encoding="utf-8-sig")
    verified.to_csv(destination / "announcement_totals.csv", index=False, encoding="utf-8-sig")
    print(f"公告数：{details['链接'].nunique()}，保留记录数：{len(details)}")
    print(f"已解析中标金额行数：{details['中标金额_元'].notna().sum()} / {len(details)}")
    print(f"可解析且无冲突的公告总金额数：{len(verified)}")
    print(f"总金额冲突公告数：{totals.loc[conflicts, '链接'].nunique()}")
    if not matches.empty:
        print("按关键词统计去重公告数（关键词之间可重叠）：")
        print(matches.groupby("搜索关键词")["链接"].nunique().to_string())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    clean(args.source, args.destination)
