"""Optional Playwright checks of the site's documented entry point and mobile menus."""
from pathlib import Path
import os
import shutil
import subprocess
import sys
import time
from urllib.request import urlopen
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
PORT = int(os.getenv("TEST_PORT", "8171"))
PAGES = "--pages" in sys.argv
PREFIX = "/elizaolarean.com" if PAGES else ""
OUTPUT = ROOT / "dist-pages" / "elizaolarean.com" if PAGES else ROOT / "dist"
URL = f"http://127.0.0.1:{PORT}{PREFIX}"
proc = subprocess.Popen([sys.executable, "build.py", "--serve", "--port", str(PORT)] + (["--pages"] if PAGES else []),
                        cwd=ROOT, stderr=subprocess.DEVNULL)
try:
    for i in range(100):
        assert proc.poll() is None, "start command failed"
        try:
            with urlopen(URL + "/", timeout=1) as r:
                if r.status == 200:
                    break
        except OSError:
            time.sleep(.08)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
        pg = browser.new_page(viewport={"width": 1360, "height": 900})
        pg.set_default_timeout(6000)
        errors = []
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.on("requestfailed", lambda r: errors.append((r.url, r.failure)) if r.failure != "net::ERR_ABORTED" else None)
        pg.on("response", lambda r: errors.append((r.url, r.status)) if r.status >= 400 else None)
        pg.on("request", lambda r: errors.append(r.url) if not r.url.startswith(URL) else None)
        pg.goto(URL + "/")
        if pg.locator("#gift[open]").count():
            pg.keyboard.press("Escape")
            pg.wait_for_selector("#gift", state="detached")
        assert pg.locator(".feature").count() == 3
        pg.locator(".features a").first.click()
        assert pg.locator("h1").inner_text() == "Prima data in Mauritius?"
        pg.locator(".switch").click()
        assert pg.locator("h1").inner_text() == "First time in Mauritius?"
        pg.locator(".brand").click()
        assert pg.url == URL + "/en/"
        pg.goto(URL + "/?lang=en")
        pg.wait_for_url(URL + "/en/")
        pg.goto(URL + "/en/?lang=ro")
        pg.wait_for_url(URL + "/")
        pg.goto(URL + "/about-me/?lang=en")
        pg.wait_for_url(URL + "/en/about-me/")
        pg.locator(".switch").click()
        assert pg.locator("h1").inner_text() == "DESPRE"
        pg.locator(".expand").click()
        pg.locator("#subnav a").first.click()
        assert pg.locator(".listing .card").count() == 9
        pg.locator(".brand").click()
        pg.locator("input").fill("Veneția")
        pg.locator("input").press("Enter")
        pg.wait_for_url("**/articole/**")
        pg.locator("input").fill("venetia")
        assert pg.locator(".card:visible").count() >= 1
        pg.locator("select").select_option("2018")
        assert not pg.locator('.card[data-year="2017"]:visible').count()
        pg.locator("input").fill("zzz-no-results")
        assert pg.locator(".card:visible").count() == 0
        pg.goto(URL + "/")
        assert pg.locator("svg a").count() == 69
        pg.locator('a[data-code="RO"]').focus()
        pg.keyboard.press("Enter")
        pg.wait_for_url("**/locuri-vizitate/#RO")
        pg.locator("#RO a").click()
        assert pg.locator("h1").inner_text() == "Romania"
        pg.set_viewport_size({"width": 390, "height": 844})
        pg.goto(URL + "/")
        pg.locator(".toggle").click()
        pg.locator(".expand").click()
        assert pg.locator("#subnav").is_visible()
        pg.keyboard.press("Escape")
        assert not pg.locator("#subnav").is_visible()
        pg.locator('#nav a[href$="/inspiratie/"]').click()
        assert pg.locator(".gallery .feature").count() == 8
        pg.locator(".gallery .feature").last.click()
        assert pg.locator("article").count() == 1
        routes = sorted("/" + x.relative_to(OUTPUT).as_posix().removesuffix("index.html")
                        for x in OUTPUT.rglob("index.html"))
        for width in [320, 768, 1360]:
            pg.set_viewport_size({"width": width, "height": 850})
            for path in routes:
                resp = pg.goto(URL + path)
                assert resp.ok, path
                pg.wait_for_selector("body main", state="attached")
                pg.evaluate("document.fonts.ready")
                pg.evaluate("Promise.all(Array.from(document.images, i => {i.loading = 'eager'; return i.decode()}))")
                assert pg.url.startswith(URL + "/"), pg.url
                if pg.evaluate("document.documentElement.scrollWidth > innerWidth + 1"):
                    errors.append(("overflow", width, path))
                if pg.evaluate("Array.from(document.images).some(i => i.complete && !i.naturalWidth)"):
                    errors.append(("broken image", width, path))
            print(f"{width}px checked {len(routes)} routes", flush=True)
        browser.close()
        assert not errors, errors[:12]
        print("Navigation, responsive layouts, map, gallery, search and languages passed.")
finally:
    proc.terminate()
    proc.wait()
