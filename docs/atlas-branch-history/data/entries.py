# -*- coding: utf-8 -*-
"""条目汇总与字段口径（canonical entries）。"""

from entries_history import HISTORY_ENTRIES
from entries_academic import ACADEMIC_ENTRIES
from entries_museum import MUSEUM_ENTRIES
from entries_folklore import FOLKLORE_ENTRIES
from entries_contemporary import CONTEMPORARY_ENTRIES

ENTRIES = (
    HISTORY_ENTRIES
    + ACADEMIC_ENTRIES
    + MUSEUM_ENTRIES
    + FOLKLORE_ENTRIES
    + CONTEMPORARY_ENTRIES
)

CORE_TIERS = ["史料", "志书", "学术", "馆藏", "民间说法"]
SUPPLEMENTARY_TIERS = ["当代记录"]
ALL_TIERS = CORE_TIERS + SUPPLEMENTARY_TIERS

# 证据层级排序（用于报告/台账展示）
TIER_ORDER = {t: i for i, t in enumerate(ALL_TIERS)}

# 字段顺序：literature-by-branch.tsv 列名
TSV_COLUMNS = [
    "entry_id",
    "relation",
    "branch_id",
    "branch_label",
    "evidence_tier",
    "source_type",
    "title",
    "author",
    "publication",
    "year",
    "source_url",
    "alt_url",
    "locator",
    "quote",
    "parts",
    "era",
    "branch_scope",
    "provable_facts",
    "unverified_claims",
    "form_scope",
    "color_scope",
    "access_status",
    "origin",
    "notes",
]

# 允许的部件词表（首段标签用于统计；未在词表内的按原文保留）
PART_TAGS = [
    "头饰",
    "发式",
    "上衣",
    "领褂",
    "背心",
    "长衫",
    "围腰",
    "飘带",
    "腰带",
    "裤",
    "裙",
    "鞋",
    "绑腿",
    "童帽",
    "银饰",
    "刺绣",
    "扎染布",
    "布料",
    "背被",
    "香包",
    "披毡",
    "羊皮",
    "整体",
    "其他",
]
