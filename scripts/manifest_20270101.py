# -*- coding: utf-8 -*-
"""2027-01-01 早报：在 manifest.json briefings 头部插入今日记录（幂等守卫）。"""
import json, os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(BASE, "manifest.json")
m = json.load(open(p, encoding="utf-8"))
assert m["briefings"][0]["date"] != "2027-01-01", "manifest 已存在今日记录，幂等中止"
assert m["briefings"][0]["date"] == "2026-12-31"
m["briefings"].insert(0, {"date": "2027-01-01", "title": "今日金价早报", "weekday": "周五"})
open(p, "w", encoding="utf-8", newline="\n").write(json.dumps(m, ensure_ascii=False, indent=2) + "\n")
print("manifest briefings:", len(m["briefings"]), "head:", m["briefings"][0])
