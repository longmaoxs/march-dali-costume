# -*- coding: utf-8 -*-
"""复用第七批社交路 CDP 实现，对总合并离线报告做双视口自检并保存 JSON。"""
import importlib.util
import json
import tempfile
from pathlib import Path

BASE = Path('/Users/louis/orca/workspaces/march-dali-costume/jinhua-atlas-pilot')
source = BASE / 'build/jinhua-branch/batch-07-social/cdp_qa7.py'
spec = importlib.util.spec_from_file_location('cdp_qa7_reuse', source)
qa = importlib.util.module_from_spec(spec)
spec.loader.exec_module(qa)
qa.tempfile = tempfile
qa.URL = (BASE / 'build/jinhua-branch/report.html').as_uri()

out = {}
for width, height in ((1400, 1000), (390, 844)):
    result = qa.run(width, height)
    assert result['count'] == 62 and result['valid'] == 62, result
    assert result['remote'] == 0 and not result['overflow'], result
    out[f'{width}x{height}'] = result

path = BASE / 'build/jinhua-branch/batch-07-merge/gates/cdp-qa.json'
path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps(out, ensure_ascii=False, indent=2))
print('saved', path)
