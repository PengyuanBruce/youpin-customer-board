# -*- coding: utf-8 -*-
"""把客户维度快照归一成构建侧认的扁平 5 列格式，并做「当日缺失回退」。

背景（2026-12-07）：
  1569452「客户明细」卡导出的列定义是结构化对象（列名在 cells[0].props.label），
  构建侧 nb_build.load_customer_metrics 只认顶层字符串列名 + 顶层 columns/values，
  所以新抓的封套件必须归一，否则整页客户匹配为 0。

  另外平台该卡单日快照约 2,0xx 行，12-05 那天我们 426 家名单里有 74 家没有记录；
  为避免整页出现大片 `--`，缺失家按「上一份更早的干净单日件」回落，行内 ds 保留真实来源日，
  meta 里写 fallbackFrom / fallbackRows，页面据此提示，不冒充当天值。

用法：
    python build\\nb_fix_cust.py --ds 20261205 --fallback 20261203
"""
from __future__ import annotations

import argparse
import glob
import io
import json
import os

RAW = r"D:\AWB\公司数据管理大屏Agent\project\build\compass_raw"
COLS = ["ds", "admin_mbr_id", "公司名称", "拍档销售", "当前优爆品数"]


def _label(c):
    """列定义取名字：字符串 / {name} / {cells:[{props:{label}}]} 都兼容。"""
    if isinstance(c, str):
        return c
    if not isinstance(c, dict):
        return None
    for k in ("name", "title", "label", "key"):
        if c.get(k):
            return c[k]
    cells = c.get("cells") or []
    if cells and isinstance(cells[0], dict):
        props = cells[0].get("props") or {}
        return props.get("label") or props.get("name")
    return None


def _payload(path):
    d = json.load(io.open(path, encoding="utf-8"))
    if "columns" in d:                       # 扁平旧件
        return d.get("meta") or {}, d.get("columns") or [], d.get("values") or []
    v = (((d.get("response") or {}).get("data") or {}).get("value") or {})
    return d.get("meta") or {}, v.get("columns") or [], v.get("values") or []


def _cell(row, i):
    if i is None or i >= len(row):
        return None
    c = row[i]
    return c.get("v") if isinstance(c, dict) else c


def index(path):
    """-> (meta, {(id,name): {"id","name","sales","count","ds"}}) 按 id 优先、名字兜底。"""
    meta, cols, vals = _payload(path)
    names = [_label(c) for c in cols]
    pos = {n: i for i, n in enumerate(names) if n}
    i_ds, i_id = pos.get("ds"), pos.get("admin_mbr_id")
    i_nm, i_sl, i_cnt = pos.get("公司名称"), pos.get("拍档销售"), pos.get("当前优爆品数")
    if i_nm is None or i_cnt is None:        # 无名列 → 按已知 5 列位
        i_ds, i_id, i_nm, i_sl, i_cnt = 0, 1, 2, 3, 4
    by_id, by_name = {}, {}
    for row in vals:
        cid = _cell(row, i_id)
        nm = _cell(row, i_nm)
        cnt = _cell(row, i_cnt)
        if cnt is None:
            continue
        rec = {"id": (str(cid).strip() if cid else ""), "name": nm or "",
               "sales": _cell(row, i_sl) or "", "count": cnt,
               "ds": str(_cell(row, i_ds) or meta.get("ds") or "").strip()}
        if rec["id"]:
            by_id[rec["id"]] = rec
        if rec["name"]:
            by_name[str(rec["name"]).strip()] = rec
    return meta, by_id, by_name


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ds", default="20261205")
    ap.add_argument("--fallback", default="20261203")
    a = ap.parse_args()

    cur_p = os.path.join(RAW, f"yb-customer-{a.ds}.json")
    fb_p = os.path.join(RAW, f"yb-customer-{a.fallback}.json")
    cmeta, c_id, c_name = index(cur_p)
    fmeta, f_id, f_name = index(fb_p) if os.path.exists(fb_p) else ({}, {}, {})

    # 以当前件为主，缺的用回落件补（同一家只出一行）
    rows, seen = [], set()
    for rec in list(c_id.values()) + [r for k, r in c_name.items() if not r["id"]]:
        key = rec["id"] or rec["name"]
        if key in seen:
            continue
        seen.add(key)
        rows.append([rec["ds"] or a.ds, rec["id"], rec["name"], rec["sales"], rec["count"]])

    fb_rows = 0
    for rec in list(f_id.values()) + [r for k, r in f_name.items() if not r["id"]]:
        key = rec["id"] or rec["name"]
        if key in seen:
            continue
        # 同一家公司按名字再挡一次
        if rec["name"] and any(r[2] == rec["name"] for r in rows):
            continue
        seen.add(key)
        rows.append([rec["ds"] or a.fallback, rec["id"], rec["name"], rec["sales"], rec["count"]])
        fb_rows += 1

    out = {
        "meta": {
            "capturedAt": cmeta.get("capturedAt"),
            "reportId": cmeta.get("reportId") or "1569452",
            "tab": "客户明细",
            "ds": a.ds,
            "rowCount": len(rows),
            "colCount": len(COLS),
            "fallbackFrom": a.fallback,
            "fallbackRows": fb_rows,
            "normalizedBy": "nb_fix_cust.py",
        },
        "columns": COLS,
        "values": rows,
    }
    dst = os.path.join(RAW, f"yb-customer-{a.ds}.json")
    # 备份必须放在子目录：留在 RAW 根下会被 nb_build 的 yb-customer-*.json 通配当成最新快照
    bakdir = os.path.join(RAW, "_rawcust")
    os.makedirs(bakdir, exist_ok=True)
    bak = os.path.join(bakdir, f"yb-customer-{a.ds}.raw.json")
    if not os.path.exists(bak):
        os.replace(cur_p, bak)
    with io.open(dst, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False)
    print(f"{dst}: {len(rows)} 行（当天 {len(rows) - fb_rows} + 回落 {fb_rows} 来自 {a.fallback}）")
    print(f"原始件已备份：{bak}")


if __name__ == "__main__":
    main()
