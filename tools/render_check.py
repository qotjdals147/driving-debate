# -*- coding: utf-8 -*-
"""로컬 렌더·동작 검증 (Playwright) — 390×844 모바일 + 1280 데스크톱

    LD_LIBRARY_PATH=/workspace/lib/usr/lib/x86_64-linux-gnu python3 tools/render_check.py
"""
import functools
import http.server
import pathlib
import socketserver
import threading

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
SHOTS = pathlib.Path("/workspace/projects/driving-debate/_screens/local")


class Server(socketserver.TCPServer):
    allow_reuse_address = True


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve():
    handler = functools.partial(Quiet, directory=str(ROOT))
    httpd = Server(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, httpd.server_address[1]


def main():
    SHOTS.mkdir(parents=True, exist_ok=True)
    httpd, port = serve()
    ok = True
    base = "http://127.0.0.1:%d" % port
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--no-sandbox"])
        page = browser.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                                is_mobile=True, has_touch=True)
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(base + "/", wait_until="networkidle")
        page.wait_for_timeout(400)

        total = page.evaluate("window.SNACK.items.length")
        print("items:", total)
        if total != 105:
            print("FAIL count"); ok = False

        ov = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
        print("h-overflow:", ov)
        if ov > 1:
            print("FAIL overflow"); ok = False

        print("counter:", page.locator("#counter").inner_text())
        print("first q:", page.locator("#question").inner_text()[:40])
        page.screenshot(path=str(SHOTS / "01-card.png"))

        # 투표
        page.locator("#voteA").click()
        page.locator("#voteB").click()
        page.wait_for_timeout(150)
        va, vb = page.locator("#numA").inner_text(), page.locator("#numB").inner_text()
        print("votes:", va, vb)
        if (va, vb) != ("1", "1"):
            print("FAIL vote"); ok = False
        keys = page.evaluate("Object.keys(localStorage)")
        print("storage keys:", keys)
        if "ap_driving_debate_v1" not in keys:
            print("FAIL storage key"); ok = False

        # 전체 한 바퀴: 중복 0 확인
        seen = set()
        dup = 0
        for i in range(105):
            q = page.locator("#question").inner_text()
            if q in seen:
                dup += 1
            seen.add(q)
            page.locator("#next").click()
            page.wait_for_timeout(15)
        print("cycle: unique", len(seen), "dup", dup, "| done visible:", page.locator("#done").is_visible())
        if len(seen) != 105 or dup:
            print("FAIL shuffle queue"); ok = False
        if not page.locator("#done").is_visible():
            print("FAIL completion panel"); ok = False
        page.screenshot(path=str(SHOTS / "02-done.png"))

        # 새로 섞기
        page.locator("#reshuffle").click()
        page.wait_for_timeout(150)
        print("after reshuffle:", page.locator("#counter").inner_text())

        # 필터
        page.locator(".chip", has_text="주차·아파트").click()
        page.wait_for_timeout(150)
        print("filter:", page.locator("#badge").inner_text(), page.locator("#counter").inner_text())
        if page.locator("#counter").inner_text().split("/")[1].strip() != "21":
            print("FAIL filter count"); ok = False

        # 딥링크
        page.goto(base + "/?q=parking-03", wait_until="networkidle")
        page.wait_for_timeout(300)
        dl = page.locator("#question").inner_text()
        print("deeplink:", dl[:40])
        if "이중주차" not in dl:
            print("FAIL deeplink"); ok = False
        page.screenshot(path=str(SHOTS / "03-deeplink.png"))

        # 데스크톱
        d = browser.new_page(viewport={"width": 1280, "height": 900})
        d.goto(base + "/", wait_until="networkidle")
        d.wait_for_timeout(300)
        dov = d.evaluate("document.documentElement.scrollWidth - window.innerWidth")
        print("desktop h-overflow:", dov)
        if dov > 1:
            print("FAIL desktop overflow"); ok = False
        d.screenshot(path=str(SHOTS / "04-desktop.png"), full_page=True)

        errs = [e for e in errors if "adsbygoogle" not in e and "fonts.g" not in e]
        print("js errors:", errs[:4])
        if errs:
            print("WARN js errors"); ok = False
        browser.close()
    httpd.shutdown()
    print("RESULT:", "PASS" if ok else "FAIL")
    raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main()
