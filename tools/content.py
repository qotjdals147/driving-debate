# -*- coding: utf-8 -*-
"""운전·주차 논쟁 — 콘텐츠 설정과 문항 조립"""

from items_highway import ITEMS as HIGHWAY
from items_parking import ITEMS as PARKING
from items_passenger import ITEMS as PASSENGER
from items_city import ITEMS as CITY
from items_etiquette import ITEMS as ETIQUETTE

SITE_KEY = "driving-debate"
BADGE_ALL = "전체"

FACETS = [
    ("all", "전체"),
    ("highway", "고속도로·차선"),
    ("parking", "주차·아파트"),
    ("passenger", "동승자·조수석"),
    ("city", "시내·교차로"),
    ("etiquette", "매너·사고"),
]

GROUPS = [
    ("highway", HIGHWAY),
    ("parking", PARKING),
    ("passenger", PASSENGER),
    ("city", CITY),
    ("etiquette", ETIQUETTE),
]

ITEMS = []
for facet, rows in GROUPS:
    for row in rows:
        ITEMS.append(dict(row, facet=facet))
