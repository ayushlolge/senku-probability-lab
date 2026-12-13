"""Test Senku over loopback in clean browser contexts. No test hooks in the page."""
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright, expect, Error
from launch import has_api, offline


def exercise(browser, url, width, height):
    context = browser.new_context(viewport={"width":width,"height":height},
                                  has_touch=width<500, reduced_motion="reduce")
    try:
        page = context.new_page()
        page.set_default_timeout(6000)
        problems = []
        page.on("pageerror", lambda err: problems.append(str(err)))
        page.on("response", lambda response: problems.append(str(response.status))
                if "/api/" in response.url and response.status>=400 else None)
        page.goto(url+"/lesson", wait_until="domcontentloaded")

        def stage(name):
            expect(page.locator("#stage")).to_contain_text(name)
            if page.locator("html").evaluate("(el) => el.scrollWidth > el.clientWidth"):
                raise AssertionError(f"Horizontal overflow at {width} on {name}")

        def press(selector):
            button = page.locator(selector)
            if width<500:
                button.tap()
            else:
                button.press("Enter")

        stage("Keep")
        expect(page.locator(".dice button")).to_have_count(36)
        for item in ("26","35","44","53","62"):
            press("#out-"+item)
        press(".go")
        stage("Mark")
        page.reload()
        stage("Mark")
        expect(page.locator("#out-11")).to_be_disabled()
        for item in ("26","44","62"):
            press("#out-"+item)
        press(".go")
        stage("Calculate")
        page.locator("#value").fill("3/5")
        press(".go")
        stage("Compare")
        expect(page.locator(".solution")).to_have_text("3 / 5")
        press(".go")
        stage("Keep")
        press("#actions .secondary")
        expect(page.locator(".solution")).to_have_text("3 / 9 = 1/3")
        press("#topic-cards")
        stage("Keep")
        expect(page.locator(".cards button")).to_have_count(52)
        for group in ("jacks","queens","kings"):
            press('[aria-label="Toggle all '+group+'"]')
        press(".go")
        stage("Mark")
        for rank in "JQK":
            press("#out-H"+rank)
        press(".go")
        stage("Calculate")
        page.locator("#value").fill("25%")
        press(".go")
        expect(page.locator(".solution")).to_have_text("3 / 12 = 1/4")
        press("#topic-bags")
        stage("Keep")
        press("#out-ar")
        press("#out-br")
        press(".go")
        stage("Mark")
        press("#out-ar")
        press(".go")
        stage("Calculate")
        page.locator("#value").fill("1/2")
        press(".go")
        expect(page.locator(".solution")).to_have_text("9 / 18 = 1/2")
        press(".choices button:nth-child(3)")
        expect(page.locator(".solution")).to_have_text("45 / 50 = 9/10")
        press("#topic-detector")
        stage("Predict")
        expect(page.locator("#groups")).to_be_hidden()
        press(".go")
        stage("Construct")
        for selector in ("#tp", "#fp", "#part", "#fp", ".go"):
            press(selector)
        stage("Confirm")
        page.reload()
        stage("Confirm")
        press(".go")
        stage("Compare")
        press(".go")
        stage("Review")
        expect(page.locator(".solution")).to_contain_text("1/3")
        expect(page.locator(".dots.fp i")).to_have_count(198)
        press(".go")
        stage("New population")
        page.locator("#value").fill("50%")
        press(".go")
        stage("Explore")
        expect(page.locator(".solution")).to_contain_text("11/12")
        press(".choices button:first-child")
        expect(page.locator(".solution")).to_contain_text("1/2")
        press(".go")
        stage("Design")
        drafts = []
        page.on("request", lambda r: drafts.append(r.url) if r.method == "POST" else None)
        page.locator("#dial").fill("12")
        expect(page.locator("#verdict")).to_have_text("Below target")
        page.locator("#dial").press("ArrowLeft")
        expect(page.locator("#number")).to_have_text("33")
        expect(page.locator("#share")).to_have_text("75.0%")
        if drafts:
            raise AssertionError("A slider preview unexpectedly submitted a turn")
        press(".go")
        stage("Explain")
        page.reload()
        stage("Explain")
        page.locator("#count-total").fill("132")
        press(".go")
        stage("The limit")
        expect(page.locator(".solution")).to_have_text("99 / 132 = 75%")
        press(".go")
        stage("Field notes")
        page.locator("#count-part").fill("24")
        page.locator("#count-pool").fill("30")
        press(".go")
        expect(page.locator("#speech")).to_contain_text("every animal frame")
        expect(page.locator("#count-part")).to_have_value("24")
        page.locator("#count-pool").fill("40")
        press(".go")
        stage("Reflection")
        expect(page.locator(".solution")).to_have_text("24 / 40 = 3/5")
        press(".restart")
        stage("Predict")
        press(".go")
        stage("Construct")
        for selector in ("#part", "#tp", "#pool", "#tp", "#fp", ".go"):
            press(selector)
        stage("Calculate")
        page.locator("#value").fill("99%")
        press(".go")
        expect(page.locator("#speech")).to_contain_text("groups are right")
        page.locator("#value").fill("99/198")
        press(".go")
        stage("Review")
        expect(page.locator(".solution")).to_contain_text("1/2")
        if problems:
            raise AssertionError(problems)
        print(f"PASS {width}x{height} · rule comparison, refresh, correction",flush=True)
    finally:
        context.close()


def main():
    if has_api():
        from api import running_api as start
        print("Testing FastAPI")
    else:
        start = offline
        print("Testing standard library server only")
    with start(0) as url, sync_playwright() as p:
        candidates = ([{"executable_path":str(Path(sys.argv[1]).resolve())}] if len(sys.argv)>1
                      else [{"channel":"chrome"},{"channel":"msedge"},{}])
        for opts in candidates:
            try:
                browser = p.chromium.launch(headless=True,timeout=10000,**opts)
            except Error as exc:
                print(str(exc).splitlines()[0])
                continue
            try:
                print("Testing",opts or "Playwright Chromium")
                for size in [(1280,900),(360,820)]:
                    exercise(browser,url,*size)
            finally:
                browser.close()
            return
        raise SystemExit("No browser launched. Use the project Python to run -m playwright install chromium.")


if __name__ == "__main__":
    main()
