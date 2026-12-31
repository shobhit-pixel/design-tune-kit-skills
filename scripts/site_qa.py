"""Real-browser checks for the built website (run site/build.py first)."""
import functools,http.server,re,sys,threading
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
SITE=ROOT/"site"/"_out"
passed=[]
def check(name,condition):
    if not condition:raise AssertionError(name)
    passed.append(name)
PREFIX="/design-tune-kit-skills/"  # GitHub Pages serves a project site below the repository name.
class Server(http.server.ThreadingHTTPServer):
    def handle_error(self,request,client_address):
        if not isinstance(sys.exc_info()[1],ConnectionError):super().handle_error(request,client_address)  # the browser closing early is not a failure

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
    def translate_path(self,path):
        if not path.startswith(PREFIX):return str(SITE/"__missing__")
        return super().translate_path("/"+path[len(PREFIX):])

CONTRAST=r"""(() => {
  const rgb = (c) => { const m = c.match(/[\d.]+/g); return m ? m.map(Number) : [0, 0, 0, 0]; };
  const lum = ([r, g, b]) => [r, g, b].map((v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }).reduce((a, v, i) => a + v * [0.2126, 0.7152, 0.0722][i], 0);
  const background = (el) => { for (; el; el = el.parentElement) { const c = rgb(getComputedStyle(el).backgroundColor); if (c.length < 4 || c[3] > 0.5) return c; } return [255, 255, 255]; };
  const failures = [];
  for (const el of document.querySelectorAll('body *')) {
    if (![...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim()) || !el.getClientRects().length || el.closest('.skip,.layers,option')) continue;
    const style = getComputedStyle(el); const a = lum(rgb(style.color)), b = lum(background(el));
    const ratio = (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
    const large = parseFloat(style.fontSize) >= 24 || (parseFloat(style.fontSize) >= 18.66 && Number(style.fontWeight) >= 700);
    if (ratio < (large ? 3 : 4.5)) failures.push(`${el.tagName} "${el.textContent.trim().slice(0, 30)}" ${ratio.toFixed(2)}`);
  }
  return failures;
})()"""

def main():
    server=Server(("127.0.0.1",0),functools.partial(Quiet,directory=str(SITE)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    base=f"http://127.0.0.1:{server.server_port}{PREFIX}"
    pages=sorted(p.name for p in SITE.glob("*.html"))
    skills=len(list((ROOT/"skills").glob("*/SKILL.md")))
    for name in pages:
        text=(SITE/name).read_text(encoding="utf-8")
        for target in re.findall(r'(?:href|src)="([^"]+)"',text):
            if target.startswith(("http","#")):continue
            check(f"{name} link {target}",(SITE/target.split("#")[0]).is_file())
            if "#" in target:check(f"{name} anchor {target}",f'id="{target.split("#")[1]}"' in (SITE/target.split("#")[0]).read_text(encoding="utf-8"))
        repo="https://github.com/shobhit-pixel/design-tune-kit-skills/"
        for target in re.findall(rf'href="{repo}(?:blob|tree)/main/([^"#]+)"',text):
            check(f"repository link {target}",(ROOT/target).exists())
    with sync_playwright() as p:
        browser=p.chromium.launch()
        external=[]
        def open_page(name,width=1280,**options):
            context=browser.new_context(viewport={"width":width,"height":850},**options)
            context.grant_permissions(["clipboard-read","clipboard-write"],origin=base.split(PREFIX)[0])
            page=context.new_page();errors=[]
            page.on("pageerror",lambda e:errors.append(str(e)));page.on("console",lambda m:errors.append(m.text) if m.type=="error" else None)
            page.on("request",lambda r:external.append(r.url) if not r.url.startswith((base,"data:")) else None)
            page.goto(base+name,wait_until="load");return context,page,errors
        for name in pages:
            for width in (320,768,1280):
                context,page,errors=open_page(name,width)
                check(f"{name} {width}px no overflow",page.evaluate("document.documentElement.scrollWidth<=innerWidth"))
                check(f"{name} {width}px no console errors",not errors)
                check(f"{name} {width}px one h1",page.locator("h1").count()==1)
                levels=page.evaluate("[...document.querySelectorAll('h1,h2,h3,h4')].map(h=>+h.tagName[1])")
                check(f"{name} heading levels do not skip",all(b<=a+1 for a,b in zip(levels,levels[1:])))
                narrow=page.evaluate("[...document.querySelectorAll('.cmd pre')].filter(e=>e.getClientRects().length&&e.getBoundingClientRect().width<Math.min(180,e.parentElement.clientWidth)).length")
                check(f"{name} {width}px commands stay readable",narrow==0)
                broken=page.evaluate("""[...document.querySelectorAll('th')].filter(c=>c.getClientRects().length).some(c=>c.textContent.split(/\\s+/).some(w=>{const s=document.createElement('canvas').getContext('2d');s.font=getComputedStyle(c).font;return s.measureText(w).width>c.clientWidth}))""")
                check(f"{name} {width}px table headings keep whole words",not broken)
                if width==320:  # Linux fonts are wider than Windows ones, so test with a wide font everywhere
                    page.add_style_tag(content="body,button,select,input,summary{font-family:Verdana,'DejaVu Sans',sans-serif!important}pre,code{font-family:'Courier New','DejaVu Sans Mono',monospace!important}")
                    check(f"{name} 320px no overflow with wide fonts",page.evaluate("document.documentElement.scrollWidth<=innerWidth"))
                context.close()
        check("no third-party requests",not external)
        for name in pages:
            for scheme in ("light","dark"):
                context,page,_=open_page(name,color_scheme=scheme,reduced_motion="reduce")
                failures=page.evaluate(CONTRAST)
                check(f"{name} {scheme} text contrast: {failures[:4]}",not failures);context.close()
            context,page,errors=open_page(name)
            missing=[]
            page.on("response",lambda r:missing.append(r.url) if r.status>=400 else None)
            page.reload();page.evaluate("document.querySelectorAll('img').forEach(i=>i.loading='eager')");page.wait_for_load_state("networkidle")
            check(f"{name} assets load under the repository subpath",not missing and page.evaluate("[...document.images].every(i=>i.complete&&i.naturalWidth>0)"))
            for href in [a.get_attribute("href") for a in page.locator("header nav a").all()]:
                if not href.startswith("http"):check(f"{name} nav {href}",page.request.get(base+href).ok)
            buttons=page.locator("[data-copy]:visible")
            for i in range(buttons.count()):
                button=buttons.nth(i)
                expected=button.get_attribute("data-copy") or button.evaluate("b=>b.closest('.cmd').querySelector('pre').textContent")
                button.click()
                actual=page.evaluate("navigator.clipboard.readText()")
                if actual.replace("\r\n","\n")!=expected:raise AssertionError(f"{name} copy button {i}: {actual[:60]!r}")
            if buttons.count():passed.append(f"{name} {buttons.count()} copy buttons")
            context.close()
        context,page,errors=open_page("skills.html")
        cards=page.locator(".skill:visible")
        check("explorer lists every skill",cards.count()==skills)
        page.get_by_label("Search").fill("gsap");check("search narrows",0<cards.count()<skills and page.locator('[data-name="gsap"]').is_visible())
        page.get_by_label("Search").fill("");page.get_by_label("Category").select_option("media")
        check("category filter",0<cards.count()<skills and not page.locator('[data-name="gsap"]').is_visible())
        page.get_by_label("Category").select_option("");page.get_by_label("Install for").select_option("codex")
        check("agent changes command",page.locator('[data-name="gsap"] pre').inner_text().endswith("--skill gsap --agent codex"))
        page.locator('[data-name="gsap"] .cmd button').click()
        check("copy command",page.evaluate("navigator.clipboard.readText()").endswith("--skill gsap --agent codex"))
        page.locator('[data-name="gsap"] [data-label="Copy example prompt"]').click()
        check("copy prompt",page.evaluate("navigator.clipboard.readText()").startswith("Use the gsap skill"))
        page.get_by_label("Search").fill("zzzz");check("empty search",cards.count()==0 and page.locator("#count").inner_text().startswith("0 of"))
        context.close()
        context,page,errors=open_page("start.html")
        for agent in ("claude-code","codex","cursor","github-copilot","gemini-cli"):
            page.get_by_label("AI agent").select_option(agent)
            for system in ("windows","macos","linux"):
                page.get_by_label("Operating system").select_option(system)
                page.get_by_label("Setup").select_option("skills")
                check(f"guide {agent} {system} skills",page.locator("#cmd-skills").inner_text()==f"npx skills add shobhit-pixel/design-tune-kit-skills --skill '*' --agent {agent}" and not page.locator("#mcp-steps").is_visible())
                page.get_by_label("Setup").select_option("mcp")
                server_text=page.locator("#cmd-server").inner_text()
                check(f"guide {agent} {system} server",("py -3" in server_text)==(system=="windows"))
                if agent=="cursor":check(f"guide {agent} {system} shows no unverified config",not page.locator("#mcp-config").is_visible())
                else:check(f"guide {agent} {system} config","design-tune-kit" in page.locator("#cmd-mcp").inner_text())
        page.locator("#cmd-skills + button").click();check("guide copy",page.evaluate("navigator.clipboard.readText()").startswith("npx skills add"))
        check("guide no errors",not errors);context.close()
        context,page,_=open_page("index.html",color_scheme="light")
        page.keyboard.press("Tab");check("keyboard reaches skip link first",page.evaluate("document.activeElement.textContent")=="Skip to content")
        page.get_by_role("button",name="Bakery").click();check("identity switch",page.locator(".stage").get_attribute("data-project")=="bakery")
        page.get_by_role("button",name="Before").press("Enter");check("before by keyboard",page.locator(".stage").get_attribute("data-state")=="before")
        page.get_by_role("button",name="Dark theme").click();page.reload()
        check("theme persists",page.locator("html").get_attribute("data-theme")=="dark")
        for _ in range(20):page.mouse.wheel(0,600);page.wait_for_timeout(40)
        page.wait_for_timeout(600);check("sections revealed on scroll",page.evaluate("[...document.querySelectorAll('main section')].every(s=>getComputedStyle(s).opacity==='1')"));context.close()
        context,page,_=open_page("index.html",reduced_motion="reduce")
        check("reduced motion shows everything",page.locator(".reveal").count()==0);context.close()
        running="document.getAnimations().filter(a=>a.playState==='running').length"
        context,page,errors=open_page("index.html");page.wait_for_timeout(500)
        check("motion runs",page.evaluate(running)>0 and page.locator(".hero-gl").is_visible())
        page.locator(".story-step[data-step='4']").evaluate("e=>scrollTo({top:e.getBoundingClientRect().top+scrollY-innerHeight*.5,behavior:'instant'})");page.wait_for_timeout(600)
        check("scroll story follows the reader",page.locator(".story-screen").get_attribute("data-step")=="4")
        check("skill river lists every skill once to assistive technology",page.locator(".marquee a:not([aria-hidden])").count()==skills)
        check("home no errors",not errors);context.close()
        context,page,_=open_page("index.html",reduced_motion="reduce");page.wait_for_timeout(500)
        check("no animation under reduced motion",page.evaluate(running)==0 and page.locator(".hero-gl:visible").count()==0)
        context.close()
        context,page,_=open_page("index.html",java_script_enabled=False)
        check("readable without script",page.locator("main section").first.is_visible() and page.locator(".marquee a").count()==skills and page.locator(".story-step:visible").count()==4);context.close()
        check("demos page is gone",not (SITE/"demos.html").exists())
        browser.close()
    server.shutdown()
    print(f"PASS: {len(passed)} website checks")
if __name__=="__main__":main()
