"""Run the welcome on desktop, touch and keyboard. Accepts a running homepage URL."""
import shutil
import sys

from playwright.sync_api import sync_playwright


def check(browser, url, *, mobile=False, keyboard=False, reduced=False, route=None):
    errors = []
    w, h = (390, 844) if mobile else (1360, 900)
    pg = browser.new_page(viewport={"width":w, "height":h}, has_touch=mobile, is_mobile=mobile,
                          reduced_motion="reduce" if reduced else "no-preference")
    if route:
        pg.route("**/*", route)
    pg.set_default_timeout(8000)
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.on("response", lambda r: errors.append((r.url, r.status)) if r.status >= 400 else None)
    pg.on("request", lambda r: errors.append(r.url) if not r.url.startswith(url) else None)
    home = url + ("en/" if mobile else "")
    pg.goto(home)
    pg.evaluate("document.fonts.ready")
    pg.evaluate("Promise.all(Array.from(document.querySelectorAll('#gift img'), i => i.decode()))")
    dialog = pg.locator("#gift[open]")
    button = pg.locator(".gift-hit")
    assert dialog.is_visible() and button.is_visible()
    assert dialog.evaluate("d => d.scrollWidth <= d.clientWidth && d.scrollHeight <= d.clientHeight")
    assert pg.locator("#gift-title").inner_text() == ("A gift for you" if mobile else "Un cadou pentru tine")
    assert pg.locator("#gift-count").inner_text() == ("0 of 10" if mobile else "0 din 10")
    assert pg.locator(".gift-hearts svg").count() == 10
    for i in range(1,11):
        if keyboard:
            assert button.evaluate("b => document.activeElement === b")
            pg.keyboard.press("Enter" if i % 2 else "Space")
        elif mobile:
            button.tap()
        else:
            button.click()
        if i < 10:
            assert pg.locator(".gift-filled").count() == i
            assert pg.locator("#gift-count").inner_text().startswith(str(i)+" ")
            assert dialog.is_visible() and not pg.locator(".gift-opening").count()
            if reduced:
                assert not pg.locator(".gift-piece").count()
    if not reduced:
        assert pg.locator(".gift-filled").count() == 10
        assert pg.locator(".gift-opening .gift-piece").count() >= 40
        pg.wait_for_function("""() => {
          const lid = document.querySelector('.gift-lid')
          return lid && lid.getBoundingClientRect().y <
            document.querySelector('.gift-box').getBoundingClientRect().y - 55
        }""")
    dialog.wait_for(state="detached", timeout=1000 if reduced else 4000)
    assert pg.url == home and pg.locator(".features a").first.is_visible()
    assert pg.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
    pg.locator(".features a").first.click()
    assert pg.locator("article").count() == 1 and not pg.locator("#gift").count()
    pg.locator(".brand").click()
    assert pg.url == home and not dialog.count(), "Reappeared while reading"
    pg.reload()
    assert dialog.is_visible(), "Expected replay on reload"
    pg.keyboard.press("Escape")
    dialog.wait_for(state="detached")
    assert not errors, errors[:5]
    print(f"Passed {home} {w}px keyboard={keyboard} reduced={reduced}", flush=True)
    pg.close()


if __name__ == "__main__":
    url = (sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000/").rstrip("/") + "/"
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=shutil.which("chromium"))
        check(browser, url)
        check(browser, url, mobile=True)
        check(browser, url, keyboard=True, reduced=True)
        pg = browser.new_page(java_script_enabled=False)
        pg.goto(url)
        assert pg.locator(".features a").first.is_visible() and not pg.locator("#gift").count()
        print("Passed without JavaScript.")
        browser.close()
