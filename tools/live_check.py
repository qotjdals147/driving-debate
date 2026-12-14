# -*- coding: utf-8 -*-
"""라이브 검증 — 390×844 모바일 + 1280 데스크톱, 셔플 큐·투표·딥링크·정적 파일 응답

    LD_LIBRARY_PATH=/workspace/lib/usr/lib/x86_64-linux-gnu python3 tools/live_check.py
"""
import pathlib

import requests
from playwright.sync_api import sync_playwright

URL = "https://driving-debate.pages.dev/"
DL = pathlib.Path("/workspace/downloads")
SHOTS = pathlib.Path("/workspace/projects/driving-debate/_screens/live")

PATHS = ["/", "/ads.txt", "/robots.txt", "/sitemap.xml", "/privacy/", "/terms/", "/og.png"]


def main():
    ok = True
    SHOTS.mkdir(parents=True, exist_ok=True)
    for p in PATHS:
        r = requests.get(URL.rstrip("/") + p, timeout=25)
        print("HTTP", r.status_code, p, len(r.content))
        if r.status_code != 200:
            ok = False
    if "google.com, pub-1889583966867923" not in requests.get(URL + "ads.txt", timeout=20).text:
        print("FAIL ads.txt body"); ok = False
    if "driving-debate.pages.dev/privacy/" not in requests.get(URL + "sitemap.xml", timeout=20).text:
        print("FAIL sitemap body"); ok = False

    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--no-sandbox"])
        page = browser.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                                is_mobile=True, has_touch=True)
        errs = []
        page.on("pageerror", lambda e: errs.append(str(e)))
        page.goto(URL, wait_until="networkidle")
        page.wait_for_timeout(1200)

        total = page.evaluate("window.SNACK.items.length")
        print("items:", total)
        if total != 105:
            print("FAIL count"); ok = False

        ov = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
        print("h-overflow:", ov)
        if ov > 1:
            print("FAIL overflow"); ok = False

        print("counter:", page.locator("#counter").inner_text())
        print("q:", page.locator("#question").inner_text()[:50])
        page.screenshot(path=str(DL / "driving-debate-live-mobile-2026-12-14-top.png"))
        page.add_style_tag(content=".topbar{position:static !important}")
        page.screenshot(path=str(DL / "driving-debate-live-mobile-2026-12-14.png"), full_page=True)

        page.locator("#voteA").click()
        page.locator("#voteB").click()
        page.wait_for_timeout(150)
        va, vb = page.locator("#numA").inner_text(), page.locator("#numB").inner_text()
        print("votes:", va, vb)
        if (va, vb) != ("1", "1"):
            print("FAIL vote"); ok = False
        keys = page.evaluate("Object.keys(localStorage)")
        print("keys:", keys)
        if "ap_driving_debate_v1" not in keys:
            print("FAIL storage"); ok = False

        seen, dup = set(), 0
        for _ in range(105):
            q = page.locator("#question").inner_text()
            if q in seen:
                dup += 1
            seen.add(q)
            page.locator("#next").click()
            page.wait_for_timeout(12)
        print("cycle unique:", len(seen), "dup:", dup, "done:", page.locator("#done").is_visible())
        if len(seen) != 105 or dup or not page.locator("#done").is_visible():
            print("FAIL shuffle cycle"); ok = False

        page.goto(URL + "?q=city-03", wait_until="networkidle")
        page.wait_for_timeout(500)
        dl = page.locator("#question").inner_text()
        print("deeplink:", dl[:40])
        if "황색불" not in dl:
            print("FAIL deeplink"); ok = False
        page.screenshot(path=str(SHOTS / "deeplink.png"))

        d = browser.new_page(viewport={"width": 1280, "height": 900})
        d.goto(URL, wait_until="networkidle")
        d.wait_for_timeout(700)
        dov = d.evaluate("document.documentElement.scrollWidth - window.innerWidth")
        print("desktop overflow:", dov)
        if dov > 1:
            print("FAIL desktop overflow"); ok = False
        d.screenshot(path=str(DL / "driving-debate-live-desktop-2026-12-14.png"), full_page=True)

        print("js errors:", [e for e in errs if "adsbygoogle" not in e][:4])
        browser.close()

    print("RESULT:", "PASS" if ok else "FAIL")
    raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main()
