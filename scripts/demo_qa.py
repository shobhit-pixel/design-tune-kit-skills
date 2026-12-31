"""Real-browser checks for demos/. Each existing-project pair runs the same behavior test
before and after. Build demos/react-app first (npm ci && npm run build).
"""
import functools,http.server,re,sys,threading
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
DEMOS=ROOT/"demos"
sys.path.insert(0,str(ROOT/"src"))
from creative_intelligence.project import scan_local_project,analyze,compare_profiles,EnhancementRequest
passed=[]
def check(name,condition):
    if not condition:raise AssertionError(name)
    passed.append(name)

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args):pass

def react(page,name):
    check(name+" initial list",page.locator("li").count()==3)
    page.get_by_label("Search").fill("corn");check(name+" search",page.locator("li").count()==1);page.get_by_label("Search").fill("")
    page.get_by_role("button",name="Borrow Cornflower").click()
    check(name+" borrow updates state","3 packets" in page.locator("li").nth(1).inner_text())
    check(name+" empty stock disabled",page.get_by_role("button",name="Borrow Winter lettuce").is_disabled())
    page.get_by_role("button",name="Add seed").click();check(name+" validation",page.get_by_role("alert").inner_text()=="Enter a seed name.")
    page.get_by_label("New seed").fill("Poppy");page.get_by_label("New seed").press("Enter")
    check(name+" add by keyboard",page.locator("li").count()==4)
    page.get_by_role("button",name="Dark mode").click();check(name+" theme toggle",page.get_by_role("button",name="Light mode").count()==1)

def motion(page,name):
    button=page.get_by_role("button",name="Save guide");button.click()
    check(name+" save toggles",page.locator("#save").get_attribute("aria-pressed")=="true")
    page.locator("#save").press("Enter");check(name+" keyboard toggles back",page.locator("#save").inner_text()=="Save guide")
    check(name+" all sections present",page.locator(".card").count()==5)

def accessibility(page,name):
    result=page.locator("#result")
    page.get_by_role("button",name="Send").click();check(name+" validation",result.inner_text()=="Add a valid email and a message.")
    page.locator("#email").fill("reader@example.com");page.locator("#message").fill("Quiet and bright.")
    page.locator("#message").press("Tab");page.keyboard.press("Enter")
    check(name+" submit by keyboard",result.inner_text()=="Thank you. Your feedback was noted.")

def vue(page,name):
    check(name+" initial list",page.locator("li").count()==3)
    page.get_by_role("button",name="Book Atrium").click();check(name+" requires name",page.get_by_role("status").inner_text()=="Enter your name first.")
    page.get_by_label("Seats needed").fill("8");check(name+" filter",page.locator("li").count()==2)
    page.get_by_label("Your name").fill("Rin");page.get_by_role("button",name="Book Atrium").press("Enter")
    check(name+" booking by keyboard",page.get_by_role("status").inner_text()=="Atrium booked for Rin." and page.get_by_role("button",name="Book Atrium").is_disabled())

FINISHED=re.compile(r"^\d+ of \d+ finished$")

def svelte(page,name):
    check(name+" initial count",page.get_by_text(FINISHED).inner_text()=="1 of 2 finished")
    page.get_by_label("Tidal Gardens").check();check(name+" toggle updates count",page.get_by_text(FINISHED).inner_text()=="2 of 2 finished")
    page.get_by_role("button",name="Add book").click();check(name+" validation",page.get_by_role("alert").inner_text()=="Enter a title.")
    page.get_by_label("New title").fill("Salt Road");page.get_by_label("New title").press("Enter")
    check(name+" add",page.locator("li").count()==3)
    page.get_by_role("button",name="Dark mode").click();check(name+" dark theme",page.locator("html").get_attribute("data-theme")=="dark")

def no_overflow(page):return page.evaluate("document.documentElement.scrollWidth<=innerWidth")

def main():
    server=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(Quiet,directory=str(DEMOS)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    base=f"http://127.0.0.1:{server.server_port}/"
    with sync_playwright() as p:
        browser=p.chromium.launch()
        def open_page(path,width=1280,**options):
            context=browser.new_context(viewport={"width":width,"height":800},**options)
            page=context.new_page();errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
            page.goto(base+path,wait_until="load")
            return context,page,errors
        for demo,test,path in [("react-app",react,"react-app/{v}/dist/index.html"),("vue-app",vue,"vue-app/{v}/dist/index.html"),("svelte-app",svelte,"svelte-app/{v}/dist/index.html"),("motion-upgrade",motion,"motion-upgrade/{v}/index.html"),("accessibility-fix",accessibility,"accessibility-fix/{v}/index.html")]:
            for v in ("before","after"):
                context,page,errors=open_page(path.format(v=v))
                test(page,f"{demo} {v}");check(f"{demo} {v} no script errors",not errors);context.close()
        for width in (320,768,1280):
            for path in ("react-app/after/dist/index.html","vue-app/after/dist/index.html","svelte-app/after/dist/index.html","motion-upgrade/after/index.html","accessibility-fix/after/index.html","new-site/index.html"):
                context,page,errors=open_page(path,width)
                check(f"{path} no overflow at {width}px",no_overflow(page));context.close()
        context,page,_=open_page("accessibility-fix/before/index.html",320)
        check("accessibility before really overflows at 320px",not no_overflow(page));context.close()
        context,page,_=open_page("accessibility-fix/after/index.html")
        check("accessibility after exposes labels",page.get_by_label("Email").count()==1 and page.get_by_label("Message").count()==1)
        page.keyboard.press("Tab");check("accessibility after visible focus",page.evaluate("getComputedStyle(document.activeElement).outlineStyle!=='none'"));context.close()
        visible="[...document.querySelectorAll('.card')].every(c=>getComputedStyle(c).opacity==='1')"
        context,page,_=open_page("motion-upgrade/after/index.html")
        check("motion hides only offscreen cards before scroll",page.locator(".reveal:not(.is-in)").count()>0)
        for i in range(12):page.mouse.wheel(0,500);page.wait_for_timeout(90)
        page.wait_for_timeout(600);check("motion reveals everything after scrolling",page.evaluate(visible));context.close()
        context,page,_=open_page("motion-upgrade/after/index.html",reduced_motion="reduce")
        check("motion reduced preference shows all content",page.evaluate(visible) and page.locator(".progress").count()==0);context.close()
        context,page,_=open_page("motion-upgrade/after/index.html",java_script_enabled=False)
        check("motion without script shows all content",page.locator(".reveal").count()==0 and page.locator(".card").count()==5);context.close()
        context,page,errors=open_page("new-site/index.html")
        page.get_by_role("button",name="Request booking").click();check("new site validation",page.get_by_role("status").inner_text().startswith("Enter your name"))
        page.get_by_label("Your name").fill("Sam");page.get_by_role("button",name="Request booking").click()
        check("new site booking","Thanks, Sam" in page.get_by_role("status").inner_text() and not errors);context.close()
        snippet=(ROOT/"docs/skill-shared/inspecting-styles.md").read_text(encoding="utf-8").split("```js")[1].split("```")[0]
        context,page,_=open_page("react-app/after/dist/index.html")
        seen=page.evaluate(snippet.strip().rstrip(";"))
        check("inspection snippet reads rendered brand color",any(v=="rgb(47, 107, 69)" for v,_ in seen["color"]+seen["background"]));context.close()
        browser.close()
    server.shutdown()
    for demo,a,b in [("react-app","react-app/before","react-app/after"),("vue-app","vue-app/before","vue-app/after"),("svelte-app","svelte-app/before","svelte-app/after"),("motion-upgrade","motion-upgrade/before","motion-upgrade/after"),("accessibility-fix","accessibility-fix/before","accessibility-fix/after")]:
        before=analyze(scan_local_project(DEMOS/a));after=analyze(scan_local_project(DEMOS/b))
        result=compare_profiles(before,after,EnhancementRequest(goal="Polish the existing interface"))
        check(f"{demo} static comparison: no token or dependency drift",not result.token_changes and not result.dependency_changes)
    for demo,file in [("motion-upgrade","app.js"),("accessibility-fix","app.js")]:
        check(f"{demo} application script unchanged",(DEMOS/demo/"before"/file).read_bytes()==(DEMOS/demo/"after"/file).read_bytes())
    for app,framework in (("react-app","React"),("vue-app","Vue"),("svelte-app","Svelte")):
        profile=analyze(scan_local_project(DEMOS/app/"before"))
        check(f"{app} framework detected",framework in profile.frameworks)
    for app,file in (("vue-app","App.vue"),("svelte-app","App.svelte")):
        script=[(DEMOS/app/v/"src"/file).read_text(encoding="utf-8").split("</script>")[0] for v in ("before","after")]
        check(f"{app} component logic unchanged",script[0]==script[1])
    print(f"PASS: {len(passed)} demo checks")
if __name__=="__main__":main()
