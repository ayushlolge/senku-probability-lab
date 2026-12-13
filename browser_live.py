"""Test Senku over loopback in clean browser contexts. No test hooks in the page."""
from pathlib import Path
import sys
import tempfile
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
        press("#out-26")
        press("#ask")
        press("#out-35")
        expect(page.locator("#answer")).to_contain_text("Green 3 plus gold 5")
        expect(page.locator("#out-35")).to_have_attribute("aria-pressed","false")
        page.locator("#question").fill("Why does order matter?")
        press("#sendQuestion")
        expect(page.locator("#answer")).to_contain_text("green 5 and gold 3")
        expect(page.locator("#lab .referenced")).to_have_count(2)
        press("#prompts button:first-child")
        expect(page.locator("#answer")).to_contain_text("Both dice show 4")
        expect(page.locator("#lab .referenced")).to_have_count(1)
        stage("Keep")
        press("#resume")
        expect(page.locator("#out-26")).to_be_focused()
        expect(page.locator("#out-26")).to_have_attribute("aria-pressed","true")
        for item in ("35","44"):
            press("#out-"+item)
        press(".go")
        expect(page.locator("#speech")).to_contain_text("swapping")
        stage("Quick check")
        press("#check-26")
        press("#ask")
        press("#out-62")
        expect(page.locator("#answer")).to_contain_text("Green 6")
        press("#resume")
        expect(page.locator("#check-26")).to_have_attribute("aria-pressed","true")
        press("#check-62")
        press(".checkButton")
        expect(page.locator("#speech")).to_contain_text("every match")
        expect(page.locator("#out-62")).to_have_class("outcome trace")
        expect(page.locator("#out-62")).to_have_attribute("aria-pressed","false")
        press("#editBoard")
        expect(page.locator("#out-62")).to_be_focused()
        for item in ("53","62"):
            press("#out-"+item)
        press(".go")
        stage("Mark")
        page.reload()
        stage("Mark")
        expect(page.locator("#out-11")).to_be_disabled()
        press("#ask")
        press("#out-11")
        expect(page.locator("#answer")).to_contain_text("outside")
        press("#resume")
        expect(page.locator("#out-11")).to_be_disabled()
        for item in ("26","44","62"):
            press("#out-"+item)
        press(".go")
        stage("Calculate")
        page.locator("#value").fill("3/36")
        press(".go")
        page.locator("#checkCount").fill("36")
        press(".checkButton")
        expect(page.locator(".countStrip i")).to_have_count(5)
        expect(page.locator("#value")).to_have_value("3/36")
        page.locator("#value").fill("3/5")
        press("#ask")
        page.locator("#question").fill("Why this denominator?")
        page.locator("#question").press("Enter")
        expect(page.locator("#answer")).to_contain_text("5 surviving rolls")
        page.keyboard.press("Escape")
        expect(page.locator("#value")).to_have_value("3/5")
        expect(page.locator("#value")).to_be_focused()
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
        press("#ask")
        press("#prompts button:first-child")
        expect(page.locator("#answer")).to_contain_text("ace")
        stage("Keep")
        press("#resume")
        for group in ("jacks","queens","kings"):
            press('[aria-label="Toggle all '+group+'"]')
        press("#out-HA")
        press(".go")
        expect(page.locator("#speech")).to_contain_text("ace")
        press("#check-HA")
        press(".checkButton")
        expect(page.locator("#speech")).to_contain_text("jack shows")
        expect(page.locator("#check-HJ .tag")).to_have_text("Fits")
        stage("Keep")
        press("#out-HA")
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
        page.locator("#mixGuess").fill("1/2")
        press(".checkButton")
        expect(page.locator("#speech")).to_contain_text("Half worked")
        expect(page.locator(".countStrip .marked")).to_have_count(45)
        expect(page.locator(".solution")).to_have_text("45 / 50 = 9/10")
        press(".choices button:first-child")
        expect(page.locator(".solution")).to_have_text("9 / 18 = 1/2")
        expect(page.locator("#mixGuess")).to_have_count(0)
        press(".choices button:nth-child(3)")
        expect(page.locator(".solution")).to_have_text("45 / 50 = 9/10")
        press("#ask")
        press("#prompts button:first-child")
        expect(page.locator("#answer")).to_contain_text("45 paths")
        stage("Compare")
        press("#resume")
        press("#topic-detector")
        stage("Predict")
        expect(page.locator("#ask")).to_be_hidden()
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


def interruption_checks(browser, url):
    """Simulate recognition without accessing a microphone. Drop a real response once."""
    context = browser.new_context()
    try:
        page = context.new_page()
        page.set_default_timeout(6000)
        page.add_init_script("""
            window.SpeechRecognition = class {
              start(){window.activeMic=this}
              abort(){this.onend()}
              stop(){this.onend()}
            }
            window.speechSynthesis.speak = utterance => window.reading=utterance.text
            window.speechSynthesis.cancel = () => window.reading=''
        """)
        turns = []
        page.on("request", lambda r: turns.append(r.post_data_json)
                if r.method=="POST" else None)
        page.goto(url+"/lesson")
        page.locator("#out-26").click()
        page.locator("#sound").click()
        assert "total is 8" in page.evaluate("window.reading")
        page.locator("#ask").click()
        assert not page.evaluate("window.reading")
        page.locator("#dictate").click()
        page.evaluate("activeMic.onerror({error:'not-allowed'}); activeMic.onend()")
        expect(page.locator("#micStatus")).to_contain_text("Type")
        expect(page.locator("#question")).to_be_editable()
        page.locator("#dictate").click()
        page.evaluate("activeMic.onresult({results:[[{transcript:'why bother'}]]}); activeMic.onend()")
        expect(page.locator("#question")).to_have_value("why bother")
        assert not turns
        page.locator("#question").fill("Why does order matter?")

        def lose_reply(route):
            response = route.fetch()
            assert response.ok
            route.abort()

        page.route("**/api/turns", lose_reply, times=1)
        page.locator("#sendQuestion").click()
        page.locator("#error button").click()
        expect(page.locator("#answer")).to_contain_text("36 rolls")
        assert len(turns)==2 and turns[0]==turns[1]
        assert "36 rolls" in page.evaluate("window.reading")
        page.locator("#stop").click()
        assert not page.evaluate("window.reading")
        page.locator("#repeat").click()
        assert "36 rolls" in page.evaluate("window.reading")
        page.locator("#dictate").click()
        page.locator("#resume").click()
        page.evaluate("activeMic.onresult({results:[[{transcript:'late result'}]]})")
        expect(page.locator("#question")).to_have_value("")
        expect(page.locator("#out-26")).to_have_attribute("aria-pressed","true")
        assert "total is 8" in page.evaluate("window.reading")
        print("PASS interruption, simulated voice and lost response retry", flush=True)
    finally:
        context.close()


def restart_checks(browser, start):
    """The same browser cookie must restore one profile on a new port and server."""
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/"restart.sqlite3"
        context = browser.new_context(viewport={"width":360,"height":820},has_touch=True)
        page = context.new_page()
        page.set_default_timeout(6000)
        try:
            with start(0,path=path) as url:
                page.goto(url+"/lesson")
                page.locator("#out-26").tap()
                page.locator(".go").tap()
                expect(page.locator("#check-26")).to_be_visible()
                assert any(c["httpOnly"] and c["expires"]>0 for c in context.cookies())
            with offline(0,path=path) as url:
                page.goto(url+"/lesson")
                expect(page.locator("#check-26")).to_be_visible()
                expect(page.locator("#out-26")).to_have_attribute("aria-pressed","true")
                page.locator("#progress summary").tap()
                expect(page.locator("#skills")).to_contain_text("Revisit")
                if page.locator("html").evaluate("(el) => el.scrollWidth > el.clientWidth"):
                    raise AssertionError("Profile layout overflow")
                page.locator("#nextPractice").tap()
                page.locator("#actions .restart").tap()
                for tile in ["35","44","53","62"]:
                    page.locator("#out-"+tile).tap()
                page.locator(".go").tap()
                expect(page.locator("#stage")).to_contain_text("Mark")
            with start(0,path=path) as url:
                page.goto(url+"/lesson")
                page.locator("#progress summary").tap()
                expect(page.locator("#skills")).to_contain_text("Corrected")
                page.locator("#nextPractice").tap()
                expect(page.locator("#stage")).to_contain_text("Practice")
                expect(page.locator("#topic-cards")).to_have_attribute("aria-current","page")
                page.locator("#progress summary").tap()
                page.locator("#clearProfile").tap()
                page.locator("#cancelReset").tap()
                expect(page.locator("#skills")).to_contain_text("Corrected")
                page.locator("#clearProfile").tap()
                page.locator("#deleteProgress").tap()
                expect(page.locator("#topic-dice")).to_have_attribute("aria-current","page")
                page.reload()
                page.locator("#progress summary").tap()
                expect(page.locator("#skills [data-status=new]")).to_have_count(4)
                expect(page.locator("#nextPractice")).to_have_count(0)
                print("PASS restart, saved practice and confirmed reset", flush=True)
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
                interruption_checks(browser,url)
                restart_checks(browser,start)
                for size in [(1280,900),(360,820)]:
                    exercise(browser,url,*size)
            finally:
                browser.close()
            return
        raise SystemExit("No browser launched. Use the project Python to run -m playwright install chromium.")


if __name__ == "__main__":
    main()
