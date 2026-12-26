#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""给 verify_offline.js 注入绝对路径（ego-browser 的 nodejs 进程 cwd 为空）。"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
WS = os.path.abspath(os.path.join(HERE, "..", ".."))
REPORT = os.path.join(WS, "build", "atlas-texts-r20", "report.html")
QA_BUILD = os.path.join(WS, "build", "atlas-texts-r20", "offline-qa.json")
QA_DOCS = os.path.join(HERE, "offline-qa.json")

print("const reportPathInjected = " + json.dumps(REPORT) + ";")
print("const qaOutPathInjected = " + json.dumps(QA_BUILD) + ";")
print("const docsQaOutPathInjected = " + json.dumps(QA_DOCS) + ";")
