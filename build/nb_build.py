# -*- coding: utf-8 -*-
"""新大屏B：优爆品 & 市场热卖品（四板块）

数据源（均由大屏A 每日采集落在 compass_raw）：
  优爆品-销售  youpin3-sales-full.json
  优爆品-客服  youpin3-kefu-full.json
  热卖品-销售  hot-sales-sales.json
  热卖品-客服  hot-sales-kefu.json

 产出：build/nb_board.json + index.html（四板块，一个 sheet 一个板块）。
 周增长：取数日数值 − 上周日数值（逐人各算，2026-12-09 用户定口径），
         用本项目自有的日更历史（nb_history.json）计算；基线缺失时显示 --，绝不换口径顶替。
"""

import glob
import io
import json
import os
import re
import sys
from datetime import date, datetime, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import nb_config as C  # noqa: E402

HISTORY = os.path.join(HERE, "nb_history.json")


# ---------------- 基础工具 ----------------
def norm(s):
    return (s or "").replace("\u3000", "").strip()


def num(v):
    if v is None or v == "" or v == "null":
        return None
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def pct_of(count, target):
    if count is None or not target:
        return None
    return count / target * 100


PCT_MISMATCH = []


def pct_calc(count, target, plat=None, ctx=""):
    """完成率一律用「数量 / 目标」现算；平台列只作一致性校验。

    平台「达成率」是比例小数（0.877 = 87.7%）。旧逻辑只在 pct<=1.5 时 ×100，
    结果 1.5~3 区间整段漏换：Ⅳ 李岩 156% 显示成 1.6%、苏梓梦 155% 显示成 1.5%，
    Ⅲ 库亚涛 295% 显示成 3.0%（2026-12-09 用户指出「季度完成率不对」）。
    """
    local = None
    if count is not None and target not in (None, 0):
        local = count / target * 100
    if plat is None:
        return local
    # 平台这一列恒为比例小数（0.877=87.7%、5.75=575%），统一 ×100；
    # 旧代码按「<=1.5 才乘」猜量级，把 1.5~3 段整段漏掉。
    norm = plat * 100
    if local is not None and abs(norm - local) > 0.5:
        PCT_MISMATCH.append(f"{ctx} 平台 {round(norm, 2)}% vs 现算 {round(local, 2)}%")
    return local if local is not None else norm


def week_sort_key(item):
    """按周增长降序；无基线（None）一律置底，且保持原相对顺序。"""
    w = item.get("week")
    return (1, 0) if w is None else (0, -w)


def sort_by_week(rows):
    rows.sort(key=week_sort_key)
    return rows


def extras_last(rows):
    """不归属任何团队的人固定排在表尾，不参与周增长排序（2026-11-26 用户要求）。"""
    extras = getattr(C, "EXTRA_SALES", [])
    if not extras:
        return rows
    keep = [r for r in rows if r.get("name") not in extras]
    tail = [r for r in rows if r.get("name") in extras]
    rows[:] = keep + tail
    return rows


def load_value(fname):
    p = os.path.join(C.RAW_DIR, fname)
    if not os.path.exists(p):
        return None, {}
    with open(p, "r", encoding="utf-8") as f:
        d = json.load(f)
    v = d["response"]["data"]["value"]
    return d, v


def parse_file(fname, idx):
    """按给定文件名与列索引解析，返回 (ds, {name: {...}})。"""
    d, v = load_value(fname)
    if not v:
        return None, {}
    rows = v.get("values") or []
    out = {}
    ds = None
    for r in rows:
        name = norm(r[idx["name"]].get("v"))
        if not name:
            continue
        cnt = num(r[idx["count"]].get("v"))
        tgt = num(r[idx["target"]].get("v"))
        if tgt == 0:
            # 平台对「客户已全部改派/未下发」的人返回 0：那是没目标，不是目标为零
            tgt = None
        out[name] = {
            "count": cnt,
            "target": tgt,
            "pct": pct_calc(cnt, tgt, num(r[idx["pct"]].get("v")), f"{fname}:{name}"),
            "p4p": num(r[idx["p4p"]].get("v")),
        }
        if ds is None and "ds" in idx:
            ds = r[idx["ds"]].get("v")
    if isinstance(ds, str):
        ds = ds.strip().split(" ")[0].replace("-", "").replace("/", "")
        if len(ds) >= 8 and ds[:8].isdigit():
            ds = f"{ds[:4]}-{ds[4:6]}-{ds[6:8]}"
    if ds is None:
        ds = (d.get("meta") or {}).get("ds")
    return ds, out


def seed_history(h):
    """把 compass_raw 里的 hist-* 历史快照灌进本地历史库（只补不覆盖已有日期）。"""
    import glob
    pats = [("hist-youpin3-sales-*.json", "you_sales", C.FILES["you_sales"][1]),
            ("hist-youpin3-kefu-*.json", "you_kefu", C.FILES["you_kefu"][1]),
            ("hist-hot-sales-*.json", "hot_sales", C.FILES["hot_sales"][1]),
            ("hist-hot-kefu-*.json", "hot_kefu", C.FILES["hot_kefu"][1])]
    seeded = []
    for pat, key, idx in pats:
        for p in sorted(glob.glob(os.path.join(C.RAW_DIR, pat))):
            ds, data = parse_file(os.path.basename(p), idx)
            if not ds or not data:
                continue
            record(h, ds, key, data)
            seeded.append(f"{key}@{ds}")
    return seeded


def parse_section(key):
    """返回 (ds, {name: {count,target,pct,p4p}})。pct 统一换算成百分数。"""
    fname, idx = C.FILES[key]
    ds, out = parse_file(fname, idx)
    if ds is None:
        d, v = load_value(fname)
        ds = (d.get("meta") or {}).get("ds")
        if isinstance(ds, str):
            ds = ds.strip().split(" ")[0].replace("-", "").replace("/", "")
            if len(ds) >= 8 and ds[:8].isdigit():
                ds = f"{ds[:4]}-{ds[4:6]}-{ds[6:8]}"
    return ds, out


# ---------------- 历史（周增长基线） ----------------
def load_history():
    if not os.path.exists(HISTORY):
        return {}
    with open(HISTORY, "r", encoding="utf-8") as f:
        return json.load(f)


def save_history(h):
    with open(HISTORY, "w", encoding="utf-8") as f:
        json.dump(h, f, ensure_ascii=False, indent=1)


def record(h, ds, key, data):
    if not ds:
        return
    slot = h.setdefault(ds, {}).setdefault(key, {})
    for name, m in data.items():
        slot[name] = {"count": m["count"], "p4p": m["p4p"]}


# 2026-12-09 起周增长口径改为「取数日 vs 上周日」，原 week_anchor/last_week_window 已废弃删除，
# 见下方 last_sunday / week_delta。


def last_sunday(ds):
    """ds 之前最近的一个周日（周一~周六回退到上一个周日，周日回退 7 天）。"""
    d = datetime.strptime(ds, "%Y-%m-%d").date()
    back = (d.weekday() + 1) % 7 or 7
    return d - timedelta(days=back)


def week_delta(h, ds, key, field):
    """周增长 = 当前数据日数值 − **上周日**数值，逐人各算各的。

    2026-12-09 用户定口径（取代原来的「上周一~周五」窗口）：
    以周一到周日为一周，本周增量 = 取数日 − 上周日收盘；这样周一也有数，
    不会像旧口径那样在数据日=周一时整表为 0。
    """
    if not ds:
        return {}, {"base": None, "end": None, "status": "无数据日"}
    try:
        base = last_sunday(ds)
    except ValueError:
        return {}, {"base": None, "end": ds, "status": "数据日非法"}
    hb = (h.get(base.isoformat()) or {}).get(key)
    he = (h.get(ds) or {}).get(key)
    if not hb:
        return {}, {"base": base.isoformat(), "end": ds, "status": "周日基线缺失"}
    if not he:
        return {}, {"base": base.isoformat(), "end": ds, "status": "末端缺失"}
    out = {}
    for name, cur in he.items():
        b = (hb.get(name) or {}).get(field)
        c = (cur or {}).get(field)
        if b is None or c is None:
            continue
        out[name] = c - b
    return out, {"base": base.isoformat(), "end": ds, "status": "ok"}


# ---------------- 组装 ----------------
def company_target(read_ds=None):
    """公司口径季度目标（优品3.0 拍档公司卡「当季度累计目标」）。

    该卡 31 列但**列名全为空**，且列序与客服表不同（目标在下标 10，不是 16）：
    7=当前优爆品数、10=当季度累计目标、11=达成率（2026-11-26 实测）。
    优先按列名取，取不到再回落到固定下标。
    """
    d, v = load_value("youpin3-company.json")
    if not v:
        return None
    labels = [c.get("name") if isinstance(c, dict) else c for c in (v.get("columns") or [])]
    rows = v.get("values") or []
    if not rows:
        return None
    ti = 10
    if "当季度累计目标" in labels:
        ti = labels.index("当季度累计目标")
    cell = rows[0][ti]
    return num(cell.get("v") if isinstance(cell, dict) else cell)


def company_block(h):
    """顶部「公司级 · 优品3.0总览」数据块 + 每日优爆品新增（2026-11-26 用户要求）。

    公司卡 31 列且列名全空，按下标取（实测）：4 服务中客户数、5 有优爆品客户数、
    6 占比、7 当前优爆品数、8 在线品数、9 优爆品占比、10 当季度累计目标、11 达成率、
    27 p4p 推广中、28 p4p 推广比例。每日新增 = 当日合计 − 上一数据日合计（客服口径即公司口径）。
    """
    d, v = load_value("youpin3-company.json")
    rows = (v or {}).get("values") or []
    if not rows:
        return None
    r = rows[0]

    def g(i):
        cell = r[i] if i < len(r) else None
        return num(cell.get("v") if isinstance(cell, dict) else cell)

    ds = str((r[0].get("v") if isinstance(r[0], dict) else r[0]) or "")[:10]
    cur = g(7)
    prev_ds = None
    prev_total = None
    for k in sorted(h.keys()):
        if k < ds and (h.get(k) or {}).get("you_kefu"):
            prev_ds, prev_total = k, sum((x.get("count") or 0) for x in h[k]["you_kefu"].values())
    day_add = round(cur - prev_total, 1) if (cur is not None and prev_total is not None) else None
    return {
        "ds": ds,
        "current": cur,
        "target": g(10),
        "pct": (g(11) or 0) * 100 if g(11) is not None else None,
        "p4p": g(27),
        "p4p_pct": (g(28) or 0) * 100 if g(28) is not None else None,
        "online": g(8),
        "online_pct": (g(9) or 0) * 100 if g(9) is not None else None,
        "customers": g(5),
        "customers_pct": (g(6) or 0) * 100 if g(6) is not None else None,
        "serving": g(4),
        "day_add": day_add,
        "day_add_base": prev_ds,
    }


def person_row(name, m, delta_c, delta_p, carry_map=None):
    """carry_map 只给「优爆品」维度用：承接值是优爆品目标，不能套到热卖目标上。"""
    m = m or {}
    target = m.get("target")
    carry = False
    if target is None and carry_map and name in carry_map:
        target = carry_map[name]
        carry = True
    missing = not m
    return {
        "name": name,
        "count": m.get("count"),
        "target": target,
        "carry": carry,
        "pct": m.get("pct") if m.get("pct") is not None else pct_of(m.get("count"), target),
        "p4p": m.get("p4p"),
        # 当天在源表里没有这个人（客户被改派/离职）时，历史差算出来的「周增长」没有意义
        "week": None if missing else (delta_c.get(name) if delta_c else None),
        "p4p_week": None if missing else (delta_p.get(name) if delta_p else None),
        "missing": missing,
    }


def _off_roster(data, roster):
    """源表里存在、但业务名单没有的人（客户改派后常见）——列出来，让人看得见差额去哪了。"""
    names = set(roster)
    out = [(n, m.get("count") or 0) for n, m in data.items() if n not in names and (m.get("count") or 0) > 0]
    out.sort(key=lambda x: -x[1])
    return out


def _gap_note(blocks):
    items = [f"{b['team']} {'、'.join(b['week_gap'])}" for b in blocks if b.get("week_gap")]
    if not items:
        return ""
    return f" 无上周日基线、未计入队周增长：{'；'.join(items)}。"


def _no_tgt_note(rows):
    """名单内有人在源表里没有目标（平台未下发）——数量照算会拉高团队完成率，必须点出来。"""
    who = [(r["name"], r["count"]) for r in rows
           if r.get("target") in (None, 0) and r.get("count") not in (None, 0)]
    if not who:
        return ""
    txt = "、".join(f"{n} {int(c)}" for n, c in who)
    return f" 平台未下发目标：{txt}（数量计入合计、目标不计，完成率会被拉高）。"


def _off_note(off):
    if not off:
        return ""
    tot = sum(c for _, c in off)
    who = "、".join(f"{n} {int(c)}" for n, c in off)
    return f" 名单外另有 {len(off)} 人（{who}）合计 {int(tot)} 个，未计入本表。"


def team_rollup(members, rows):
    tgt = cnt = p4p = 0.0
    have = 0
    weeks = []
    pweeks = []
    for r in rows:
        if r["target"] is not None:
            tgt += r["target"]
        if r["count"] is not None:
            cnt += r["count"]
            have += 1
        if r["p4p"] is not None:
            p4p += r["p4p"]
        weeks.append(r["week"])
        pweeks.append(r["p4p_week"])
    # 合计行周增长 = 有基线的成员相加；源表里没有这个人（改派走/离职）计 0。
    # 有人在表里但缺上周日基线（当天才被改派进来）→ 不计入，并在表脚注点名，
    # 否则整队周增长会因为一个新人变空（2026-12-09 陈佳慧/谢煜琰）。
    wk = sum(w for w in weeks if w is not None) if any(w is not None for w in weeks) else None
    pk = sum(w for w in pweeks if w is not None) if any(w is not None for w in pweeks) else None
    gap = [r["name"] for r in rows
           if not r["missing"] and (r["week"] is None)]
    return {
        "team": "",
        "members": len(members),
        "target": tgt if tgt else None,
        "count": cnt if have else None,
        "pct": pct_of(cnt, tgt) if tgt else None,
        "p4p": p4p if p4p else None,
        "week": wk,
        "p4p_week": pk,
        "week_gap": gap,
    }


def rollup_week_totals(h, key, win):
    """合计行的周增长 = 窗口末日合计 − 基线日合计（含两天里出现过的人）。

    逐人 delta 相加会漏掉「基线日有数、窗口内已被改派走」的人，合计会虚高
    （2026-11-26 实测 Ⅳ 客服合计虚高 349、Ⅱ 同样受影响）。
    """
    if not win or not win.get("base") or not win.get("end"):
        return None, None
    b = (h.get(win["base"]) or {}).get(key) or {}
    e = (h.get(win["end"]) or {}).get(key) or {}
    if not b or not e:
        return None, None
    bc = sum((v.get("count") or 0) for v in b.values())
    ec = sum((v.get("count") or 0) for v in e.values())
    bp = sum((v.get("p4p") or 0) for v in b.values())
    ep = sum((v.get("p4p") or 0) for v in e.values())
    return ec - bc, ep - bp


def build_section(no, sid, title, ds, roster, data, order, delta_c, delta_p, win, note):
    rows = [person_row(n, data.get(n), delta_c, delta_p) for n in order]
    return {
        "no": no,
        "id": sid,
        "title": title,
        "ds": ds,
        "note": note,
        "rows": rows,
        "week_window": win,
    }



CUSTOMER_LISTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "customers")
CUSTOMER_METRIC_GLOB = "yb-customer-*.json"


def _norm_name(s):
    if not s:
        return ""
    for ch in ("（", "）", "(", ")", " ", "\u3000", "·"):
        s = s.replace(ch, "")
    return s.strip()


def _unwrap_value(raw):
    """兼容两种落地形态：顶层 {columns,values} 与封套 {response:{data:{value:{...}}}}。"""
    if "values" not in raw and isinstance(raw.get("response"), dict):
        v = (((raw.get("response") or {}).get("data") or {}).get("value") or {})
        if v:
            return {"meta": raw.get("meta") or {}, "columns": v.get("columns") or [],
                    "values": v.get("values") or []}
    return raw


def _col_names(cols):
    """列定义可能是字符串，也可能是 {name} 或 {cells:[{props:{label}}]}，统一取名字。"""
    out = []
    for c in cols:
        if isinstance(c, str):
            out.append(c)
        elif isinstance(c, dict):
            nm = c.get("name") or c.get("title") or c.get("label")
            if not nm:
                cells = c.get("cells") or []
                if cells and isinstance(cells[0], dict):
                    nm = (cells[0].get("props") or {}).get("label")
            out.append(nm)
        else:
            out.append(None)
    return out


def load_customer_metrics(ds=None):
    """读平台客户维度快照 yb-customer-<ds>.json，返回 (ds, name->count, id->count)。"""
    files = sorted(glob.glob(os.path.join(C.RAW_DIR, CUSTOMER_METRIC_GLOB)))
    if not files:
        return None, {}, {}
    if ds:
        files = [f for f in files if ds in os.path.basename(f)] or files
    path = files[-1]
    try:
        raw = json.load(io.open(path, encoding="utf-8"))
    except Exception:
        return None, {}, {}
    raw = _unwrap_value(raw)
    cols = raw.get("columns") or []
    vals = raw.get("values") or []
    meta_ds = (raw.get("meta") or {}).get("ds")
    idx = {c: i for i, c in enumerate(_col_names(cols)) if c}
    i_name = idx.get("公司名称") or idx.get("客户名称")
    i_cnt = idx.get("当前优爆品数")
    i_id = idx.get("admin_mbr_id") or idx.get("partner_id")
    if i_name is None or i_cnt is None:
        return meta_ds, {}, {}

    def cell(v):
        if isinstance(v, dict):
            v = v.get("v")
        try:
            return float(v)
        except (TypeError, ValueError):
            return None

    by_name, by_id = {}, {}
    for row in vals:
        nm = row[i_name] if len(row) > i_name else None
        cnt = cell(row[i_cnt]) if len(row) > i_cnt else None
        if isinstance(nm, dict):
            nm = nm.get("v")
        if not nm or cnt is None:
            continue
        by_name[_norm_name(nm)] = cnt
        if i_id is not None and len(row) > i_id:
            cid = row[i_id]
            if isinstance(cid, dict):
                cid = cid.get("v")
            if cid:
                by_id[str(cid).strip()] = cnt
    return meta_ds, by_name, by_id


def load_customer_sales(ds=None):
    """同一张客户快照里的「拍档销售」列 -> (id->sales, 规范名->sales)。

    名单（首次年 / 十大行业）自带的拍档销售是导入当天的值，客户改派后会过时；
    这里读平台当前归属，供 customers_block 校正名单里的个别归属。
    """
    files = sorted(glob.glob(os.path.join(C.RAW_DIR, CUSTOMER_METRIC_GLOB)))
    if not files:
        return {}, {}
    if ds:
        files = [f for f in files if ds in os.path.basename(f)] or files
    try:
        raw = json.load(io.open(files[-1], encoding="utf-8"))
    except Exception:
        return {}, {}
    raw = _unwrap_value(raw)
    cols = _col_names(raw.get("columns") or [])
    vals = raw.get("values") or []
    idx = {c: i for i, c in enumerate(cols) if c}
    i_s = idx.get("拍档销售")
    if i_s is None:
        return {}, {}
    i_id = idx.get("admin_mbr_id") or idx.get("partner_id")
    i_nm = idx.get("公司名称") or idx.get("客户名称")

    def txt(v):
        if isinstance(v, dict):
            v = v.get("v")
        return str(v).strip() if v is not None else ""

    by_id, by_name = {}, {}
    for row in vals:
        s = txt(row[i_s]) if len(row) > i_s else ""
        if not s:
            continue
        if i_id is not None and len(row) > i_id:
            cid = txt(row[i_id])
            if cid:
                by_id[cid] = s
        if i_nm is not None and len(row) > i_nm:
            nm = txt(row[i_nm])
            if nm:
                by_name[_norm_name(nm)] = s
    return by_id, by_name


def load_customer_ds(ds):
    """同一张快照里「行级 ds == 当天」的客户键集合，用于标注回落到更早一份的客户。

    平台「客户明细」单日约 2,0xx 行，名单里会有若干家当天没有记录；
    nb_fix_cust.py 会用上一份干净单日件补行并把真实来源日写在行级 ds 上，
    这里据此区分「当天值」与「回落值」，避免把旧值当成当天值展示。
    """
    p = os.path.join(C.RAW_DIR, f"yb-customer-{ds}.json")
    if not os.path.exists(p):
        return set(), set()
    try:
        raw = json.load(io.open(p, encoding="utf-8"))
    except Exception:
        return set(), set()
    cols = [c.get("name") if isinstance(c, dict) else c for c in (raw.get("columns") or [])]
    vals = raw.get("values") or []
    idx = {c: i for i, c in enumerate(cols) if c}
    i_ds, i_id = idx.get("ds"), idx.get("admin_mbr_id")
    i_nm = idx.get("公司名称") or idx.get("客户名称")
    if i_ds is None:
        return set(), set()
    ids, names = set(), set()
    for row in vals:
        def cell(i):
            if i is None or i >= len(row):
                return None
            c = row[i]
            return c.get("v") if isinstance(c, dict) else c
        if str(cell(i_ds) or "").strip() != ds:
            continue
        cid = cell(i_id)
        if cid:
            ids.add(str(cid).strip())
        nm = cell(i_nm)
        if nm:
            names.add(_norm_name(nm))
    return ids, names


def customers_block():
    """首次年 / 十大行业两张固定名单 -> 客户级优爆品数与本周增长。"""
    out = {}
    cur_ds, cur_name, cur_id = load_customer_metrics()
    same_id, same_name = load_customer_ds(cur_ds) if cur_ds else (set(), set())
    live_sales_id, live_sales_name = load_customer_sales(cur_ds)
    prefer_sales = set(getattr(C, "CUSTOMER_SALES_PREFER", []) or [])
    # 本周基线：与人员表同口径 —— 取数日对比「上周日」（2026-12-09 用户定）
    base_ds, base_name, base_id = None, {}, {}
    files = sorted(glob.glob(os.path.join(C.RAW_DIR, CUSTOMER_METRIC_GLOB)))
    _d = datetime.strptime(cur_ds, "%Y%m%d").date() if cur_ds else None
    _sun = None
    if _d:
        _sun = _d - timedelta(days=((_d.weekday() + 1) % 7 or 7))
    older = []
    if _sun:
        _want = _sun.strftime("%Y%m%d")
        older = [f for f in files if _want in os.path.basename(f)][:1]
        if not older:
            # 上周日没采到：取「不晚于上周日」的最近一份，base_ds 会如实显示实际用了哪天
            def _fdate(f):
                m = re.search(r"(\d{8})", os.path.basename(f))
                return m.group(1) if m else ""
            earlier = [f for f in files if _fdate(f) and _fdate(f) <= _want and _fdate(f) != cur_ds]
            older = sorted(earlier, key=_fdate)[-1:]
    if not older and len(files) > 1:
        older = files[:-1]
    if older:
        keep = C.RAW_DIR
        try:
            raw = json.load(io.open(older[-1], encoding="utf-8"))
            base_ds = (raw.get("meta") or {}).get("ds")
            cols = raw.get("columns") or []
            vals = raw.get("values") or []
            idx = {c: i for i, c in enumerate(cols)}
            i_name = idx.get("公司名称") or idx.get("客户名称")
            i_cnt = idx.get("当前优爆品数")
            if i_name is not None and i_cnt is not None:
                for row in vals:
                    nm = row[i_name]
                    if isinstance(nm, dict):
                        nm = nm.get("v")
                    v = row[i_cnt]
                    if isinstance(v, dict):
                        v = v.get("v")
                    try:
                        base_name[_norm_name(nm)] = float(v)
                    except (TypeError, ValueError):
                        pass
        except Exception:
            pass

    for key, label in (("firstyear", "首次年客户"), ("top10", "十大行业客户")):
        path = os.path.join(CUSTOMER_LISTS, key + ".json")
        if not os.path.exists(path):
            continue
        payload = json.load(io.open(path, encoding="utf-8"))
        rows, miss = [], 0
        fb = 0
        for it in payload.get("rows", []):
            nm, cid = it.get("name"), it.get("id")
            cnt = cur_id.get(str(cid)) if cid else None
            if cnt is None:
                cnt = cur_name.get(_norm_name(nm))
            # 当天没有记录、由更早一份快照补上的行，标 fb，页面据此提示
            on_day = bool((cid and str(cid).strip() in same_id)
                          or (not cid and _norm_name(nm) in same_name))
            is_fb = bool(cnt is not None and not on_day)
            if is_fb:
                fb += 1
            base = base_id.get(str(cid)) if cid else None
            if base is None:
                base = base_name.get(_norm_name(nm))
            week = None
            if cnt is not None and base is not None:
                week = cnt - base
            if cnt is None:
                miss += 1
            sales = it.get("sales") or ""
            live = ((live_sales_id.get(str(cid).strip()) if cid else None)
                    or live_sales_name.get(_norm_name(nm)))
            if live and live in prefer_sales:
                sales = live
            rows.append({"name": nm, "sales": sales,
                         "count": cnt, "week": week,
                         "industry": it.get("命中赛道") or it.get("二级行业") or "",
                         "fb": is_fb})
        out[key] = {"source": payload.get("source"), "ds": cur_ds,
                    "base_ds": base_ds, "count": len(rows), "missing": miss,
                    "fallback": fb, "rows": rows}
    return out


def main():
    h = load_history()
    seeded = seed_history(h)
    warnings = []
    if seeded:
        print("历史基线已灌入：", "、".join(seeded))

    you_s_ds, you_s = parse_section("you_sales")
    you_k_ds, you_k = parse_section("you_kefu")
    hot_s_ds, hot_s = parse_section("hot_sales")
    hot_k_ds, hot_k = parse_section("hot_kefu")

    for key, data in (("you_sales", you_s), ("you_kefu", you_k),
                      ("hot_sales", hot_s), ("hot_kefu", hot_k)):
        ds = {"you_sales": you_s_ds, "you_kefu": you_k_ds,
              "hot_sales": hot_s_ds, "hot_kefu": hot_k_ds}[key]
        record(h, ds, key, data)

    def deltas(key, ds):
        c, w1 = week_delta(h, ds, key, "count")
        p, w2 = week_delta(h, ds, key, "p4p")
        return c, p, w1

    yc, yp, yw = deltas("you_sales", you_s_ds)
    kc, kp, kw = deltas("you_kefu", you_k_ds)
    sc, sp, sw = deltas("hot_sales", hot_s_ds)
    kkc, kkp, kw2 = deltas("hot_kefu", hot_k_ds)

    # ---- Ⅰ 优爆品 · 拍档销售 ----
    s1_rows = []
    team_blocks = []
    for team, members in C.TEAMS:
        tro = []
        for n in members:
            r = person_row(n, you_s.get(n), yc, yp)
            r["team"] = team
            s1_rows.append(r)
            tro.append(r)
            if r["missing"]:
                warnings.append(f"优爆品-销售：{n} 在源文件中没有数据")
        sub = team_rollup(members, tro)
        sub["team"] = team
        team_blocks.append(sub)

    # 不归属任何战队的人（2026-11-26）：数据进表，团队列「—」，不参与任何战队合计
    for n in getattr(C, "EXTRA_SALES", []):
        r = person_row(n, you_s.get(n), yc, yp)
        r["team"] = C.team_of(n)
        s1_rows.append(r)
        if r["missing"]:
            warnings.append(f"优爆品-销售：{n} 在源文件中没有数据")

    sort_by_week(s1_rows)
    extras_last(s1_rows)
    sort_by_week(team_blocks)
    off1 = _off_roster(you_s, C.SALES_ORDER)
    sec1 = {
        "no": "Ⅰ", "id": "you-sales", "title": "优爆品 · 拍档销售",
        "ds": you_s_ds, "week_window": yw, "rows": s1_rows, "teams": team_blocks,
        "note": ("优爆品目标/数/完成率/推P 取自优品3.0「拍档销售」表；完成率 = 当前优爆品数 ÷ 当季度累计目标；"
                 "周增长 = 取数日对比上周日（逐人各算）；按周增长降序排列。"
                 + _off_note(off1) + _no_tgt_note(s1_rows) + _gap_note(team_blocks)),
        "sort": "week",
    }

    # ---- Ⅱ 优爆品 · 拍档客服 ----
    s2_rows = []
    for n in C.KEFU:
        r = person_row(n, you_k.get(n), kc, kp, carry_map=C.CARRY_TARGETS)
        r["team"] = "拍档客服"
        s2_rows.append(r)
        if r["missing"]:
            warnings.append(f"优爆品-客服：{n} 在源文件中没有数据")
    kefu_roll = dict(team_rollup(C.KEFU, s2_rows), team="客服合计")
    # 合计目标取「拍档公司」卡口径：平台把个别人目标置空（汤青芬）后，
    #   逐人相加会漏掉未下发/未分配的部分（2026-11-26 用户指出 134,903 不对）。
    ct = company_target()
    if ct:
        kefu_roll["target"] = ct
        kefu_roll["pct"] = pct_of(kefu_roll.get("count"), ct)
        kefu_roll["unalloc"] = round(ct - sum((r.get("target") or 0) for r in s2_rows), 1)
    _w, _pw = rollup_week_totals(h, "you_kefu", kw)
    if _w is not None:
        kefu_roll["week"], kefu_roll["p4p_week"] = _w, _pw
    sort_by_week(s2_rows)
    sec2 = {
        "no": "Ⅱ", "id": "you-kefu", "title": "优爆品 · 拍档客服",
        "ds": you_k_ds, "week_window": kw, "rows": s2_rows,
        "teams": [kefu_roll],
        "note": ("取自优品3.0「拍档客服」表；完成率 = 当前优爆品数 ÷ 当季度累计目标，按周增长降序排列。"
                 + (f"合计目标取「拍档公司」卡 {kefu_roll.get('target'):,.0f}，"
                    + ("与 11 人目标之和一致。" if not kefu_roll.get("unalloc")
                       else f"其中 {kefu_roll.get('unalloc'):,.0f} 为未下发/未分配部分，逐人相加会少算。")
                    if kefu_roll.get("target") else "")
                 + " 目标为空白的人员（平台未下发）显示 --，不做估算。"),
        "sort": "week",
    }

    # ---- Ⅲ 市场热卖品 · 拍档销售 ----
    s3_rows = []
    for n in C.HOT_SALES_ORDER:
        r = person_row(n, hot_s.get(n), sc, sp)
        r["team"] = C.team_of(n)
        s3_rows.append(r)
        if r["missing"]:
            warnings.append(f"市场热卖-销售：{n} 在源文件中没有数据")
    blocks3 = []
    for team, members in C.TEAMS:
        sub_rows = [r for r in s3_rows if r["team"] == team]
        if not sub_rows:
            continue
        sub = team_rollup([r["name"] for r in sub_rows], sub_rows)
        sub["team"] = team
        blocks3.append(sub)
    sort_by_week(s3_rows)
    extras_last(s3_rows)
    sort_by_week(blocks3)
    off3 = _off_roster(hot_s, C.HOT_SALES_ORDER)
    sec3 = {
        "no": "Ⅲ", "id": "hot-sales", "title": "市场热卖品 · 拍档销售",
        "ds": hot_s_ds, "week_window": sw, "rows": s3_rows, "teams": blocks3,
        "note": ("热卖品数 = 当季度定招品数；完成率 = 热卖品数 ÷ 当季度目标；"
                 "推P = 曾经是市场热卖且当前是定招品且在 p4p 推广中的商品数；"
                 "周增长 = 取数日对比上周日；按周增长降序（基线未补齐者置底）。"
                 + _off_note(off3) + _gap_note(blocks3)),
        "sort": "week",
    }

    # ---- Ⅳ 市场热卖品 · 拍档客服 ----
    s4_rows = []
    for n in C.HOT_KEFU:
        r = person_row(n, hot_k.get(n), kkc, kkp, carry_map=C.HOT_CARRY_TARGETS)
        r["team"] = "拍档客服"
        s4_rows.append(r)
        if r["missing"]:
            warnings.append(f"市场热卖-客服：{n} 在源文件中没有数据")
    hot_kefu_roll = dict(team_rollup(C.HOT_KEFU, s4_rows), team="客服合计")
    _w4, _pw4 = rollup_week_totals(h, "hot_kefu", kw2)
    if _w4 is not None:
        hot_kefu_roll["week"], hot_kefu_roll["p4p_week"] = _w4, _pw4
    sort_by_week(s4_rows)
    sec4 = {
        "no": "Ⅳ", "id": "hot-kefu", "title": "市场热卖品 · 拍档客服",
        "ds": hot_k_ds, "week_window": kw2, "rows": s4_rows,
        "teams": [hot_kefu_roll],
        "note": "取数口径同 Ⅲ，维度为拍档客服；按周增长降序（基线未补齐者置底）。",
        "sort": "week",
    }

    board = {
        "meta": {
            "title": "优爆品 & 市场热卖品",
            "subtitle": "拍档销售 · 拍档客服",
            "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "you_ds": you_s_ds,
            "hot_sales_ds": hot_s_ds,
            "hot_kefu_ds": hot_k_ds,
            "week_rule": "周增长 = 取数日数值 − 上周日数值（逐人各算），缺基线即 --",
            "sources": [
                "优品3.0 · 拍档销售", "优品3.0 · 拍档客服",
                "市场热卖定招 · 拍档销售", "市场热卖定招 · 拍档客服",
            ],
            "warnings": sorted(set(warnings)),
        },
        "company": company_block(h),
        "sections": [sec1, sec2, sec3, sec4],
        "customers": customers_block(),
        "report": C.report_conf(),
    }

    save_history(h)

    out_json = os.path.join(C.REPO_DIR, "board.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(board, f, ensure_ascii=False, separators=(",", ":"))

    # 汇总（供自检/汇报）
    def total(rows, k):
        vals = [r[k] for r in rows if r.get(k) is not None]
        return sum(vals) if vals else None

    print(f"优爆品 ds={you_s_ds}  热卖-销售 ds={hot_s_ds}  热卖-客服 ds={hot_k_ds}")
    print(f"Ⅰ 优爆品-销售：{len(s1_rows)} 人  数合计 {total(s1_rows,'count')}  目标合计 {total(s1_rows,'target')}")
    print(f"Ⅱ 优爆品-客服：{len(s2_rows)} 人  数合计 {total(s2_rows,'count')}  目标合计 {total(s2_rows,'target')}")
    print(f"Ⅲ 热卖-销售：{len(s3_rows)} 人  数合计 {total(s3_rows,'count')}  目标合计 {total(s3_rows,'target')}")
    print(f"Ⅳ 热卖-客服：{len(s4_rows)} 人  数合计 {total(s4_rows,'count')}  目标合计 {total(s4_rows,'target')}")
    print("周增长基线：", "有" if yc else "无（显示 --）")
    if warnings:
        print("告警：", "；".join(sorted(set(warnings))))
    # 完成率自检：平台列 vs 数量/目标 现算，差 > 0.5 个百分点就报出来
    if PCT_MISMATCH:
        print("完成率不一致（平台 vs 现算）：")
        for m in PCT_MISMATCH:
            print("   ", m)
    else:
        print("完成率自检：平台列与「数量/目标」全部一致")

    return board


if __name__ == "__main__":
    b = main()
    # 渲染页面
    import nb_render
    html = nb_render.render(b)
    with open(os.path.join(C.REPO_DIR, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)
    print("已生成 board.json 与 index.html")
