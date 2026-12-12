#!/usr/bin/env python3
"""Minimal stdlib xlsx reader: print rows as tab-separated values.

Usage: python3 xlsx_rows.py file.xlsx
Untrusted spreadsheets: only zipfile + xml parsing, no code execution.
"""
import re
import sys
import zipfile
from xml.etree import ElementTree as ET

NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def col_index(ref):
    letters = re.match(r"([A-Z]+)", ref).group(1)
    n = 0
    for ch in letters:
        n = n * 26 + (ord(ch) - 64)
    return n - 1


def read_xlsx(path):
    with zipfile.ZipFile(path) as z:
        shared = []
        if "xl/sharedStrings.xml" in z.namelist():
            root = ET.fromstring(z.read("xl/sharedStrings.xml"))
            for si in root.findall(f"{NS}si"):
                text = "".join(t.text or "" for t in si.iter(f"{NS}t"))
                shared.append(text)
        sheet_names = [n for n in z.namelist()
                       if re.match(r"xl/worksheets/sheet\d+\.xml", n)]
        for name in sorted(sheet_names):
            root = ET.fromstring(z.read(name))
            print(f"### {name}")
            for row in root.iter(f"{NS}row"):
                cells = {}
                max_col = -1
                for c in row.findall(f"{NS}c"):
                    ref = c.get("r", "A1")
                    idx = col_index(ref)
                    max_col = max(max_col, idx)
                    ctype = c.get("t")
                    v = c.find(f"{NS}v")
                    is_el = c.find(f"{NS}is")
                    if ctype == "s" and v is not None:
                        val = shared[int(v.text)]
                    elif ctype == "inlineStr" and is_el is not None:
                        val = "".join(t.text or "" for t in is_el.iter(f"{NS}t"))
                    elif v is not None:
                        val = v.text or ""
                    else:
                        val = ""
                    cells[idx] = val
                if any(cells.values()):
                    print("\t".join(cells.get(i, "") for i in range(max_col + 1)))


if __name__ == "__main__":
    read_xlsx(sys.argv[1])
