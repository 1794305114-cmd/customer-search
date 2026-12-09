#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从飞书多维表格同步客户负责人数据，重新生成 index.html"""
import os, sys, json, re
from datetime import datetime, timezone, timedelta
import urllib.request, urllib.error

APP_ID = os.environ.get("FEISHU_APP_ID", "cli_aac35ba76778dcba")
APP_SECRET = os.environ.get("FEISHU_APP_SECRET", "")
APP_TOKEN = "Yubob6KrhavZNas4jubc3OSLnJg"
TABLE_ID = "tblhyj1kTVMuW8my"
BASE = "https://open.feishu.cn/open-apis"

def post(url, payload, token=None):
    data = json.dumps(payload).encode()
    req = urllib.request.Request(url, data=data, method="POST")
    req.add_header("Content-Type", "application/json; charset=utf-8")
    if token:
        req.add_header("Authorization", "Bearer " + token)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())

def get_token():
    if not APP_SECRET:
        sys.exit("缺少 FEISHU_APP_SECRET 环境变量")
    r = post(BASE + "/auth/v3/tenant_access_token/internal",
             {"app_id": APP_ID, "app_secret": APP_SECRET})
    if r.get("code") != 0:
        sys.exit("获取 token 失败: %s" % r)
    return r["tenant_access_token"]

def txt(v):
    if v is None: return ""
    if isinstance(v, str): return v.strip()
    if isinstance(v, list):
        return "".join(x.get("text", "") if isinstance(x, dict) else str(x) for x in v).strip()
    if isinstance(v, dict): return (v.get("text") or "").strip()
    return str(v).strip()

def fetch(token):
    items, page_token = [], ""
    while True:
        p = {"page_size": 100}
        if page_token: p["page_token"] = page_token
        r = post("%s/bitable/v1/apps/%s/tables/%s/records/search" % (BASE, APP_TOKEN, TABLE_ID), p, token)
        if r.get("code") != 0:
            sys.exit("读取表格失败: %s" % r)
        d = r["data"]
        items += d.get("items") or []
        if not d.get("has_more"): break
        page_token = d.get("page_token") or ""
        if not page_token: break
    return items

def build(items):
    rows, seen = [], set()
    for it in items:
        f = it.get("fields") or {}
        n, o, note = txt(f.get("客户名称")), txt(f.get("责任人")), txt(f.get("备注"))
        if not n or n in seen: continue
        seen.add(n)
        rows.append({"n": n, "o": o, "r": note})
    rows.sort(key=lambda x: (x["o"], x["n"]))
    return rows

def main():
    token = get_token()
    items = fetch(token)
    rows = build(items)
    if not rows:
        sys.exit("同步到 0 条数据，放弃写入以免覆盖线上页面")
    tpl = open("template.html", encoding="utf-8").read()
    data = json.dumps(rows, ensure_ascii=False, separators=(",", ":"))
    out, n = re.subn(r"var DATA = \[.*?\];", lambda m: "var DATA = " + data + ";", tpl, count=1, flags=re.S)
    if n != 1:
        sys.exit("模板中未找到 DATA 占位，替换失败")
    stamp = datetime.now(timezone(timedelta(hours=8))).strftime("%Y-%m-%d %H:%M")
    out = out.replace('<meta charset="UTF-8">', '<meta charset="UTF-8">\n<meta name="last-sync" content="%s">' % stamp, 1)
    open("index.html", "w", encoding="utf-8").write(out)
    from collections import Counter
    print("同步完成: %d 条" % len(rows))
    print("分布:", dict(Counter(r["o"] for r in rows)))

if __name__ == "__main__":
    main()
