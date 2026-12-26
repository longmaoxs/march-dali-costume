#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Print the absolute-path constants that verify_offline.js needs.

ego-browser starts its nodejs process with an empty cwd, so relative paths inside
verify_offline.js cannot resolve the report. This helper prints absolute constants in
front of the script:

    python3 docs/atlas-branch-dossiers-v2/inject_verify.py \
      | cat - docs/atlas-branch-dossiers-v2/verify_offline.js | ego-browser nodejs

Nothing is measured here; it only resolves paths.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
WS = os.path.abspath(os.path.join(HERE, "..", ".."))
REPORT = os.path.join(WS, "build", "atlas-branch-dossiers-v2", "report.html")
QA_BUILD = os.path.join(WS, "build", "atlas-branch-dossiers-v2", "offline-qa.json")
QA_DOCS = os.path.join(HERE, "offline-qa.json")

print("const reportPathInjected = " + json.dumps(REPORT) + ";")
print("const qaOutPathInjected = " + json.dumps(QA_BUILD) + ";")
print("const docsQaOutPathInjected = " + json.dumps(QA_DOCS) + ";")
