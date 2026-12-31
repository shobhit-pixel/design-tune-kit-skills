"""Optional real-browser QA for the original standalone retrofit fixture.
Requires Playwright and Chromium. No external URLs or app dependencies.
"""
import json,shutil,sys,os
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from creative_intelligence.project import scan_local_project,analyze,create_plan,compare_profiles,EnhancementRequest
fixture=ROOT/"examples/retrofit-demo"
out=ROOT/"docs/retrofit-demo-results";out.mkdir(exist_ok=True)
tests=[]
def check(name,condition):
    if not condition:raise AssertionError(name)
    tests.append(name)
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get("DESIGN_TUNE_BROWSER_EXECUTABLE"),headless=True,args=["--no-sandbox"])
    for version in ("before","after"):
        for width,height in ((1280,850),(768,970),(375,812)):
            ctx=browser.new_context(viewport={"width":width,"height":height},device_scale_factor=1,reduced_motion="reduce")
            page=ctx.new_page();errors=[];page.on("pageerror",lambda error:errors.append(str(error)))
            page.goto((fixture/version/"index.html").as_uri())
            prefix=f"{version} {width}px"
            check(prefix+" initial totals",page.locator("#total").inner_text()=="3" and page.locator("#done-count").inner_text()=="1")
            check(prefix+" no horizontal overflow",page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
            page.screenshot(path=str(out/f"{version}-{width}.png"),full_page=True)
            page.get_by_role("button",name="Open",exact=True).click()
            check(prefix+" filter open",page.locator("#tasks li").count()==2)
            page.locator("#search").fill("mobile")
            check(prefix+" search",page.locator("#tasks li").count()==1)
            page.locator("#search").fill("")
            page.get_by_role("button",name="Complete Prepare component inventory").click()
            check(prefix+" change state and totals",page.locator("#done-count").inner_text()=="2" and page.locator("#tasks li").count()==1)
            page.get_by_role("button",name="Add task").click()
            check(prefix+" modal input focus",page.locator("#task-name").evaluate("(el)=>document.activeElement===el"))
            page.get_by_role("button",name="Create task").click()
            check(prefix+" required validation",page.locator("#dialog").evaluate("(el)=>el.open") and page.locator("#task-name").evaluate("(el)=>!el.validity.valid"))
            page.locator("#task-name").fill("Review design tuning")
            page.get_by_role("button",name="Create task").click()
            check(prefix+" form add and focus restore",page.locator("#total").inner_text()=="4" and page.locator("#add").evaluate("(el)=>document.activeElement===el"))
            page.get_by_role("button",name="Add task").click();page.keyboard.press("Escape")
            check(prefix+" Escape closes dialog",not page.locator("#dialog").evaluate("(e)=>e.open"))
            page.get_by_role("button",name="Dark mode").click()
            check(prefix+" dark theme",page.locator("html").get_attribute("data-theme")=="dark")
            page.screenshot(path=str(out/f"{version}-{width}-dark.png"),full_page=True)
            check(prefix+" reduced motion",page.locator("#add").evaluate("(e)=>{let s=getComputedStyle(e); return s.transitionDuration.split(',').every(v=>[0,0.00001].includes(Number.parseFloat(v)))}"))
            check(prefix+" no JS errors",not errors)
            ctx.close()
    browser.close()
before=analyze(scan_local_project(fixture/"before"));after=analyze(scan_local_project(fixture/"after"))
request=EnhancementRequest(goal="Improve existing dashboard visual hierarchy, responsive design and subtle feedback")
plan=create_plan(before,request);comparison=compare_profiles(before,after,request)
check("No detected static brand/architecture drift",comparison.status=="no-detected-structural-regressions")
check("Application JS identical",(fixture/"before/app.js").read_bytes()==(fixture/"after/app.js").read_bytes())
check("Markup identical",(fixture/"before/index.html").read_bytes()==(fixture/"after/index.html").read_bytes())
(out/"audit-and-plan.json").write_text(json.dumps({"before":before.model_dump(mode="json"),"plan":plan.model_dump(mode="json"),"after":after.model_dump(mode="json"),"comparison":comparison.model_dump(mode="json")},indent=2),encoding="utf-8")
(out/"results.json").write_text(json.dumps({"status":"passed","checks":len(tests),"assertions":tests,"scope":"Original task-board fixture only: 6 viewport/version runs, dark mode screenshots, identical markup/JS, no third-party site testing."},indent=2),encoding="utf-8")
print(f"PASS: {len(tests)} browser/static assertions; see docs/retrofit-demo-results/")
