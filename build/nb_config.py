# -*- coding: utf-8 -*-
"""新大屏B（优爆品与市场热卖品）—— 名单与口径配置。

名单完全来自业务提供的《优爆品与市场热卖品数据.xlsx》四个 sheet，
团队归属同表；不在本文件里的名字一律不上屏。
"""

REPO = "PengyuanBruce/youpin-customer-board"
REPO_DIR = r"C:\Users\admin\Desktop\个人优爆品客户跟进"
RAW_DIR = r"D:\AWB\公司数据管理大屏Agent\project\build\compass_raw"

# Ⅰ 优爆品 · 拍档销售（21 人，Excel sheet1）
TEAMS = [
    ("野狼战队", ["汤子豪", "漆螯童", "李怡萍", "邓晓东", "牛群", "程碧瑶"]),
    ("雷霆战队", ["陈建国", "王子豪", "夏锐", "高国权", "谢承杰", "王金国", "郭龙耀", "库亚涛"]),
    # 2026-12-09 用户要求：陈佳慧、谢煜琰 因客户改派已归属头狼战队，正式并入名单
    # 2026-12-09 用户：「王钢已离职，从所有大屏销售板块移除」→ 头狼战队 8 人
    ("头狼战队", ["李彬", "蒋汶桃", "张伟志", "何尧玲", "舒媛丹", "李金城",
                  "陈佳慧", "谢煜琰"]),
]

# Ⅱ 优爆品 · 拍档客服（11 人，Excel sheet2）
# 2026-11-25 用户要求去掉「陆晓菲」：平台 11-22 起不再返回她的行（客户已改派），
#   留在表里只会是一行 `--`，故从名单移除；Ⅳ 热卖客服沿用同一份名单。
KEFU = ["陈宇", "曹丽", "方琼", "罗洋清", "李岩", "谭美玲", "庞婷婷", "农路源", "苏梓梦", "古慧华", "汤青芬"]

# Ⅲ 市场热卖品 · 拍档销售（21 人 = Excel sheet3 的 17 人 + 业务补充的野狼 4 人）
# 2026-11-20 补：汤子豪 / 漆螯童 / 李怡萍 / 邓晓东（源表 hot-sales-sales.json 里本就有数据）
HOT_SALES_ORDER = ["汤子豪", "漆螯童", "李怡萍", "邓晓东",
                   "牛群", "程碧瑶", "陈建国", "王子豪", "夏锐", "高国权", "谢承杰",
                   "王金国", "郭龙耀", "库亚涛", "李彬", "蒋汶桃", "张伟志", "何尧玲",
                   "舒媛丹", "李金城", "陈佳慧", "谢煜琰"] + ["王凡", "罗金填", "文一锦", "彭方方", "吴镇城"]

# 不归属任何团队的销售：只把数据并进 Ⅰ/Ⅲ 两张表，
#   团队列显示「—」，不参与任何战队的合计/排序分组，排在表尾。
#   2026-11-26 王凡/罗金填/文一锦；2026-12-09 用户指出彭方方无团队，一并放在这里。
EXTRA_SALES = ["王凡", "罗金填", "文一锦", "彭方方", "吴镇城"]

# 首次年 / 十大行业两个客户页：名单里自带的「拍档销售」若与平台当前归属不一致，
#   且平台当前归属是这里点名的人，则以平台为准（2026-12-30 吴镇城加入两页）。
CUSTOMER_SALES_PREFER = ["吴镇城"]

# Ⅳ 市场热卖品 · 拍档客服（11 人，沿用客服名单）
HOT_KEFU = list(KEFU)

# 平台把个别人的「当季度累计目标」置空时的承接值（仅这些人在源表为 null 时生效）。
# 2026-12-09：客户改派后平台重新下发了汤青芬的优爆品目标（7,925），原承接值 5,415 作废。
#   今后平台再返回 null 就显示 `--`，不再拿旧值顶（用户明确要求「目标要重新取值」）。
CARRY_TARGETS = {}

# Ⅳ 市场热卖 · 拍档客服 的目标承接值（与优爆品是两套目标，不能混用）。
# 汤青芬的热卖「当季度目标」历史：11-15=911、11-20=911、11-22=911，平台自 11-23 起置空，
#   2026-12-09 重采仍为空；2026-11-28 用户要求该行不留空，故保留 911 承接并标注口径。
HOT_CARRY_TARGETS = {"汤青芬": 911.0}


# ---------------- 上门情况邮件推送（2026-12-07 用户要求） ----------------
# 使用场景：拍档销售在自己的手机/电脑上打开页面填写，设备上可能只有浏览器，
# 所以不能依赖邮件客户端（mailto 已废弃），必须由浏览器直接 POST 给服务端代发。
# 通道优先级：EmailJS（浏览器直连、支持跨域）→ 自定义 endpoint → 复制文字兜底。
# EmailJS 免费额度 200 封/月，公开的 public key 放前端是设计允许的，不是泄露。
# 2026-12-07 实测：formsubmit.co 返回 521（源站故障）不可用，故改走 EmailJS。
REPORT_TO = "wenyijin@qq.com"
REPORT_CC = ""

# 在 https://www.emailjs.com 建好账号后，把这三个 ID 填进来即可启用自动发信。
EMAILJS_SERVICE = "service_0z1rjbn"      # 例：service_xxxxxxx（Email Services ▸ 你新增的 SMTP 服务）
EMAILJS_TEMPLATE = "template_vrt9mpp"     # 例：template_xxxxxxx（邮件模板，变量见下方 REPORT_TEMPLATE_HINT）
EMAILJS_PUBLIC = "XTARQNN-xdQjcPOfR"       # 例：AbCdEfGhIjKlMnOp（Account ▸ General ▸ Public Key）

# 可选：自建/其它发信接口（POST JSON，字段同 report_conf()["fields"]）
REPORT_ENDPOINT = ""

# 前端会用到的模板变量（EmailJS 模板里按这个写，变量名必须是英文字母）
REPORT_TEMPLATE_HINT = {
    "subject": "邮件标题，形如 [上门情况] 客户名 · 销售 · 日期",
    "client": "客户名称", "sales": "拍档销售", "youpin": "当前优爆品",
    "week": "本周增长", "date": "提交日期", "list": "所属名单",
    "note": "上门情况", "to_email": "收件邮箱",
}


def report_conf():
    return {
        "to": REPORT_TO,
        "cc": REPORT_CC,
        "endpoint": REPORT_ENDPOINT,
        "emailjs": {
            "service": EMAILJS_SERVICE,
            "template": EMAILJS_TEMPLATE,
            "public": EMAILJS_PUBLIC,
        },
    }


def team_of(name):
    """团队归属；不属于任何战队的人返回「—」（2026-11-26：王凡/罗金填/文一锦）。"""
    for team, members in TEAMS:
        if name in members:
            return team
    return "—"


SALES_ORDER = [n for _, members in TEAMS for n in members] + EXTRA_SALES

# ---------------- 列映射（源文件列索引） ----------------
# youpin3-sales-full.json：29 列
YPS = {"name": 4, "count": 8, "target": 15, "pct": 16, "p4p": 23, "ds": 0}
# youpin3-kefu-full.json：30 列（多一个 partner_id）
YPK = {"name": 5, "count": 10, "target": 16, "pct": 17, "p4p": 24, "ds": 0}
# hot-sales-sales.json：19 列
HSS = {"name": 1, "target": 2, "count": 3, "pct": 4, "p4p": 15, "ds": 0}
# hot-sales-kefu.json：18 列
HSK = {"name": 1, "target": 2, "count": 3, "pct": 4, "p4p": 15, "ds": 0}

FILES = {
    "you_sales": ("youpin3-sales-full.json", YPS),
    "you_kefu": ("youpin3-kefu-full.json", YPK),
    "hot_sales": ("hot-sales-sales.json", HSS),
    "hot_kefu": ("hot-sales-kefu.json", HSK),
}
