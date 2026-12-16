# -*- coding: utf-8 -*-
import importlib.util
import json
import tempfile
from pathlib import Path

BASE = Path('/Users/louis/orca/workspaces/march-dali-costume/jinhua-atlas-pilot')
source = BASE / 'build/jinhua-branch/batch-07-social/cdp_qa7.py'
spec = importlib.util.spec_from_file_location('cdp_qa8_reuse', source)
qa = importlib.util.module_from_spec(spec)
spec.loader.exec_module(qa)
qa.tempfile = tempfile
qa.URL = (BASE / 'build/jinhua-branch/report.html').as_uri()

out = {}
for width, height in ((1400, 1000), (390, 844)):
    result = qa.run(width, height)
    assert result['count'] == 71 and result['valid'] == 71, result
    assert result['captions'] == 71 and result['remote'] == 0 and not result['overflow'], result
    out[f'{width}x{height}'] = result

path = BASE / 'build/jinhua-branch/batch-08/gates/cdp-qa.json'
path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps(out, ensure_ascii=False, indent=2))
print('saved', path)
