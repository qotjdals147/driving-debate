# -*- coding: utf-8 -*-
"""data.js 생성 + 문항 검증

    python3 tools/build.py
"""
import json
import pathlib
import re
import sys
from collections import Counter

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

import content  # noqa: E402

# 실명·개인정보 금지 검사 (문항·문서 어디에도 들어가면 안 되는 것)
BANNED = [
    "성민", "현우", "배성민", "심현우", "qotjdals", "comsensei", "appfactorysnb",
    "simhw", "010-", "@gmail", "@naver", "@kakao", "http://", "https://",
]


def build():
    items, counts = [], Counter()
    for it in content.ITEMS:
        facet = it["facet"]
        counts[facet] += 1
        items.append({
            "id": "%s-%02d" % (facet, counts[facet]),
            "facet": facet,
            "q": it["q"],
            "a": {"label": it["a"][0], "take": it["a"][1]},
            "b": {"label": it["b"][0], "take": it["b"][1]},
            "tip": it["tip"],
        })

    data = {
        "key": content.SITE_KEY,
        "badgeAll": content.BADGE_ALL,
        "filters": [{"key": k, "label": v} for k, v in content.FACETS],
        "items": items,
    }
    out = ROOT / "data.js"
    out.write_text(
        "window.SNACK=" + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n",
        encoding="utf-8",
    )

    total = len(items)
    print("items: %d" % total)
    print("by facet:", ", ".join("%s=%d" % (k, v) for k, v in counts.items()))

    problems = []
    if total != 105:
        problems.append("문항 수가 105가 아닙니다: %d" % total)
    for key, _ in content.FACETS:
        if key == "all":
            continue
        if counts[key] != 21:
            problems.append("%s 갈래가 21문항이 아닙니다: %d" % (key, counts[key]))
    ids = [it["id"] for it in items]
    if len(set(ids)) != len(ids):
        problems.append("중복 ID가 있습니다")
    qs = [it["q"] for it in items]
    dup = [q for q, n in Counter(qs).items() if n > 1]
    if dup:
        problems.append("중복 질문: %s" % dup[:3])
    for it in items:
        if not it["tip"] or not it["a"]["take"] or not it["b"]["take"]:
            problems.append("%s: 빈 필드" % it["id"])
        for f in (it["q"], it["a"]["take"], it["b"]["take"], it["tip"]):
            if len(f) < 15:
                problems.append("%s: 너무 짧은 문장 %r" % (it["id"], f))
        for f in (it["a"]["label"], it["b"]["label"]):
            if not f or len(f) > 22:
                problems.append("%s: 라벨 길이 %r" % (it["id"], f))
    blob = json.dumps(data, ensure_ascii=False)
    for word in BANNED:
        if word in blob:
            problems.append("금지 문자열 발견: %s" % word)

    print("고유 질문:", len(set(qs)), "/", total)
    if problems:
        print("\n".join("FAIL " + p for p in problems))
        raise SystemExit(1)
    print("검증 통과 (105문항 · 5갈래 × 21 · 중복 0 · 개인정보 0)")


if __name__ == "__main__":
    build()
