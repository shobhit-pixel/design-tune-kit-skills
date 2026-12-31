"""Build the static website from the skills in this repository. Python standard library only.
usage: python site/build.py [--root REPO] [--out DIR]
"""
import argparse,html,json,re,shutil
from pathlib import Path
REPO="shobhit-pixel/design-tune-kit-skills"
GIT=f"https://github.com/{REPO}"
esc=lambda s:html.escape(str(s),quote=True)
CATEGORIES={"design":"Design and frontend","animation":"Animation and interaction","existing-projects":"Existing-project enhancement","media":"Media production"}
# Agent IDs accepted by the skills installer.
AGENTS={"claude-code":"Claude Code","codex":"Codex","cursor":"Cursor","github-copilot":"GitHub Copilot","gemini-cli":"Gemini CLI"}
EXAMPLES={"design":"Use the {n} skill to plan and build this for my new project. Ask only what you cannot infer.","animation":"Use the {n} skill to improve motion on this page. Keep the current stack, tokens and behavior, and add a reduced-motion path.","existing-projects":"Use the {n} skill on this project. Inspect it first, keep functionality and brand, and show before and after evidence.","media":"Use the {n} skill to plan this piece. Say clearly what still has to be produced or rendered."}

def read_skills(root:Path):
    skills=[]
    for path in sorted((root/"skills").glob("*/SKILL.md")):
        text=path.read_text(encoding="utf-8")
        front=text.split("---",2)[1]
        field=lambda key:re.search(rf"^\s*{key}: (.+)$",front,re.M).group(1).strip()
        use=text.split("### In an existing project",1)[1].split("###",1)[0]
        skills.append({"name":path.parent.name,"title":re.search(r"^# (.+)$",text,re.M).group(1),"description":json.loads(field("description")),"category":field("category"),"existing":[l[2:] for l in use.splitlines() if l.startswith("- ")]})
    return skills

def command(text,label="Copy"):
    return f'<div class="cmd"><pre tabindex="0">{esc(text)}</pre><button type="button" data-copy="" data-label="{label}">{label}</button></div>'

NAV=[("index.html","Home"),("start.html","Get started"),("skills.html","Skills"),("mcp.html","MCP"),("workflows.html","Workflows"),("demos.html","Demos"),("docs.html","Docs")]
def page(name,title,description,body,extra=""):
    current=' aria-current="page"'
    nav="".join(f'<a href="{h}"{current if h==name else ""}>{t}</a>' for h,t in NAV)
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)} | DesignTuneKit</title><meta name="description" content="{esc(description)}">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self'; base-uri 'none'; form-action 'none'">
<link rel="icon" href="assets/logo.svg" type="image/svg+xml"><link rel="stylesheet" href="style.css"></head>
<body><a class="skip" href="#main">Skip to content</a>
<header class="top"><div class="wrap"><a class="brand" href="index.html"><img src="assets/logo.svg" alt="" width="32" height="32">DesignTuneKit</a><nav aria-label="Main">{nav}<a href="{GIT}">GitHub</a></nav><button type="button" id="theme">Dark theme</button></div></header>
<main id="main" class="wrap">
{body}
</main>
<footer><div class="wrap">Free and open source. Runs on your computer. This site uses no analytics or third-party requests. <a href="docs.html#privacy">Privacy</a> · <a href="{GIT}">Source</a></div></footer>
<p id="copy-status" role="status" class="skip"></p>
{extra}<script src="app.js"></script></body></html>
"""

def compare(slug,title,alt,slider=False):
    return f'<div class="compare"{" data-slider" if slider else ""}><figure><img src="assets/{slug}-before.png" alt="{esc(alt)} before" loading="lazy" width="960" height="720"><figcaption>{esc(title)}: before</figcaption></figure><figure><img src="assets/{slug}-after.png" alt="{esc(alt)} after" loading="lazy" width="960" height="720"><figcaption>{esc(title)}: after</figcaption></figure></div>'

def server_commands():
    unix=f"git clone {GIT}.git\ncd design-tune-kit-skills\npython3 -m venv .venv\n.venv/bin/python -m pip install -r requirements.txt"
    return {"windows":f"git clone {GIT}.git\ncd design-tune-kit-skills\npy -3 -m venv .venv\n.\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt","macos":unix,"linux":unix}

def mcp_commands():
    """Per-agent registration, run from inside the cloned folder."""
    win=('"$PWD\\.venv\\Scripts\\python.exe"','"$PWD\\run_server.py"');nix=('"$PWD/.venv/bin/python"','"$PWD/run_server.py"')
    def per(template):
        return {os:template.format(py=p,run=r) for os,(p,r) in {"windows":win,"macos":nix,"linux":nix}.items()}
    copilot=lambda py,run:json.dumps({"mcpServers":{"design-tune-kit":{"type":"stdio","command":py,"args":[run],"tools":["*"]}}},indent=2)
    return {
     "claude-code":{"mcp":per("claude mcp add --scope user --transport stdio design-tune-kit -- {py} {run}"),"note":"Verified: Claude Code called the tools during real tasks. Check with: claude mcp list","verify":"Start Claude Code and type /skills. The installed skills appear in the list."},
     "codex":{"mcp":per("codex mcp add design-tune-kit -- {py} {run}"),"note":"Verified: Codex called the tools during real tasks. Check with: codex mcp list","verify":"Skills are installed under .agents/skills. Ask Codex which skills are available."},
     "gemini-cli":{"mcp":per("gemini mcp add --scope user design-tune-kit {py} {run}"),"note":"Follows the Gemini CLI documentation; not tested here. Check with: gemini mcp list","verify":"Run: gemini skills list"},
     "github-copilot":{"mcp":{"windows":copilot("C:\\path\\to\\design-tune-kit-skills\\.venv\\Scripts\\python.exe","C:\\path\\to\\design-tune-kit-skills\\run_server.py"),"macos":copilot("/path/to/design-tune-kit-skills/.venv/bin/python","/path/to/design-tune-kit-skills/run_server.py"),"linux":copilot("/path/to/design-tune-kit-skills/.venv/bin/python","/path/to/design-tune-kit-skills/run_server.py")},"note":"Merge into ~/.copilot/mcp-config.json using your real paths. Follows the VS Code documentation; not tested here.","verify":"Ask Copilot in agent mode which skills are available."},
     "cursor":{"mcp":None,"note":"","verify":"Ask the Cursor agent which skills are available."}}

def build(root:Path,out:Path):
    skills=read_skills(root)
    src=root/"site"/"src"
    if out.exists():shutil.rmtree(out)
    out.mkdir(parents=True)
    shutil.copytree(root/"assets",out/"assets")
    for name in ("style.css","app.js"):shutil.copy2(src/name,out/name)
    pages={}
    home=f"""<section class="split"><div><h1>Tune the design you have. Build the one you don't.</h1>
<p class="lede">{len(skills)} agent skills and an optional local server that make your coding agent inspect a project first, then design, animate and verify within it.</p>
{command(f"npx skills add {REPO}")}<p><a class="button" href="start.html">Choose your setup</a></p></div>
<div class="stage" data-project="studio" data-state="tuned">
<div class="choices" role="group" aria-label="Example project identity"><button type="button" data-set="project:studio" aria-pressed="true">Task tool</button><button type="button" data-set="project:bakery" aria-pressed="false">Bakery</button><button type="button" data-set="project:monitor" aria-pressed="false">Server monitor</button></div>
<div class="choices" role="group" aria-label="Show before or after tuning"><button type="button" data-set="state:before" aria-pressed="false">Before</button><button type="button" data-set="state:tuned" aria-pressed="true">Tuned</button></div>
<div class="mock"><p class="title">Today</p><ul><li><span>Review</span><span>09:00</span></li><li><span>Prepare</span><span>11:30</span></li><li><span>Publish</span><span>16:00</span></li></ul><span class="act">Add item</span></div>
<p>Illustration: the same structural tune-up, expressed in each project's own type, color and corner radius.</p></div></section>
<section class="split"><div><h2>Your tokens stay the source of truth</h2><p>Before proposing a change, the skills have the agent read what is already there: framework, components, color and type tokens, motion library, themes and the commands that test the app.</p><p><a href="workflows.html">See both workflows</a></p></div>
<div class="layers" aria-hidden="true"><div>Your code and behavior</div><div>Your tokens and components</div><div>The tune-up</div></div></section>
<section><h2>Demonstrations on original projects</h2><p>Each existing-project pair passes the same behavior test before and after.</p>{compare("react","React application","Seed library list and form")}<p><a href="demos.html">All demonstrations</a></p></section>
<section class="cols"><div class="panel"><h3>Skills alone</h3><p>Plain Markdown with bundled references. No Python, no server.</p></div><div class="panel"><h3>Plus the local server</h3><p>Project scanning, enhancement planning, drift comparison and searchable guidance over stdio.</p></div><div class="panel"><h3>No DesignTuneKit bill</h3><p>No API key, account or hosting. Your AI agent and its model keep their own pricing and data policies.</p></div></section>"""
    pages["index.html"]=("Design that adapts to your project","Agent skills and a local MCP server that adapt design and motion to existing projects.",home,"")
    data={"repo":REPO,"server":server_commands(),"agents":mcp_commands()}
    options="".join(f'<option value="{k}">{v}</option>' for k,v in AGENTS.items())
    start=f"""<section><h1>Get started</h1><p class="lede">Pick your agent, operating system and setup. Skills need Node.js 22.20 or newer for the installer. The optional server needs Python 3.11 or newer and Git.</p>
<div id="guide"><div class="filters"><label>AI agent<select id="g-agent">{options}</select></label><label>Operating system<select id="g-os"><option value="windows">Windows (PowerShell)</option><option value="macos">macOS</option><option value="linux">Linux</option></select></label><label>Setup<select id="g-mode"><option value="skills">Skills only</option><option value="mcp">Skills and local MCP server</option></select></label></div>
<h2>1. Install the skills</h2><div class="cmd"><pre id="cmd-skills" tabindex="0"></pre><button type="button" data-copy="">Copy</button></div>
<p>Run it in your project folder. Add <code>--global</code> to install for your user account instead.</p><p><strong>Check:</strong> <span id="verify-skills"></span></p>
<div id="mcp-steps" hidden><h2>2. Install the local server</h2><div class="cmd"><pre id="cmd-server" tabindex="0"></pre><button type="button" data-copy="">Copy</button></div>
<h2>3. Register it with your agent</h2><div id="mcp-config"><p>Run this inside the cloned folder.</p><div class="cmd"><pre id="cmd-mcp" tabindex="0"></pre><button type="button" data-copy="">Copy</button></div><p id="mcp-note"></p></div>
<p id="mcp-none" hidden>We have not verified a current MCP configuration for this agent, so none is shown. Follow its own documentation for a local stdio server with the Python path and <code>run_server.py</code>.</p>
<p><strong>Check:</strong> ask your agent to call <code>search_knowledge</code> for "reduced motion".</p></div></div>
<noscript><p>Enable JavaScript for the interactive guide, or run:</p>{command(f"npx skills add {REPO}")}</noscript></section>
<section><h2>Update and remove</h2>{command("npx skills update")}{command("npx skills list")}{command("npx skills remove")}<p>The remove command lets you choose which skills to take out.</p></section>"""
    guide_json=json.dumps(data).replace("<","\\u003c")
    pages["start.html"]=("Get started","Tested installation commands for skills and the optional local MCP server.",start,f'<script type="application/json" id="guide-data">{guide_json}</script>\n')
    cards="".join(f"""<article class="panel skill" data-name="{s['name']}" data-category="{s['category']}" data-search="{esc((s['name']+' '+s['title']+' '+s['description']).lower())}">
<span class="tag">{CATEGORIES[s['category']]}</span><h3>{s['name']}</h3><p>{esc(s['description'])}</p>
<details><summary>In an existing project</summary><ul>{"".join(f"<li>{esc(x)}</li>" for x in s['existing'])}</ul></details>
{command(f"npx skills add {REPO} --skill {s['name']}")}
<button type="button" data-copy="{esc(EXAMPLES[s['category']].format(n=s['name']))}" data-label="Copy example prompt">Copy example prompt</button>
<p><a href="{GIT}/blob/main/skills/{s['name']}/SKILL.md">Read the skill</a></p></article>""" for s in skills)
    explorer=f"""<section><h1>Skill explorer</h1><p class="lede">The agent filter changes the install command. Every skill is plain Markdown in the open Agent Skills format, so none is limited to one agent.</p>
{command(f"npx skills add {REPO} --skill '*'","Copy install-all command")}
<div class="filters"><label>Search<input type="search" id="q" placeholder="motion, contrast, video"></label><label>Category<select id="category"><option value="">All categories</option>{"".join(f'<option value="{k}">{v}</option>' for k,v in CATEGORIES.items())}</select></label><label>Install for<select id="agent"><option value="">Ask during install</option>{options}</select></label></div>
<p id="count" role="status">{len(skills)} skills</p><h2 class="sr">Skills</h2><div class="cols" id="skills" data-repo="{REPO}">{cards}</div></section>"""
    pages["skills.html"]=("Skill explorer","Browse, search and install DesignTuneKit skills.",explorer,"")
    tools=[("Guidance","search_knowledge, get_knowledge_entry, get_related_knowledge"),("Design and code","search_design_patterns, search_code_examples, get_component_implementation, get_design_system_guidance, compare_implementation_approaches"),("Motion","search_animation_patterns, get_animation_recipe, get_motion_system_guidance"),("Video and prompts","search_video_techniques, search_prompt_templates, get_video_production_workflow"),("Quality and rights","get_accessibility_guidance, get_performance_guidance, get_browser_compatibility, get_source_provenance"),("Existing projects","analyze_project_snapshot, analyze_current_project, plan_project_enhancement, compare_project_profiles")]
    mcp=f"""<section><h1>Local MCP server</h1><p class="lede">A read-only stdio server with a bundled offline knowledge base. Your agent makes the file changes with its own tools.</p><p><a class="button" href="start.html">Install it</a></p></section>
<section><h2>Tools</h2><div class="scroll" tabindex="0"><table><tr><th scope="col">Group</th><th scope="col">Tools</th></tr>{"".join(f"<tr><th scope='row'>{a}</th><td><code>{b}</code></td></tr>" for a,b in tools)}</table></div>
<p>Prompts: <code>creative_production</code>, <code>motion_implementation</code>, <code>product_video</code>, <code>existing_project_tuning</code>. Resources: <code>creative://workflow</code>, <code>creative://existing-project-workflow</code>, <code>creative://entry/{{id}}</code>.</p></section>
<section><h2>Scanning one project</h2><p>Scanning is off unless you start the server with a project folder. It reads only eligible frontend files, skips secrets, hidden files and backend folders, and returns a profile rather than file contents.</p>{command("claude mcp add --scope local --transport stdio design-tune-kit -- /path/to/.venv/bin/python /path/to/run_server.py --project-root /path/to/your/project")}</section>"""
    pages["mcp.html"]=("MCP documentation","Tools, prompts and project scanning for the DesignTuneKit local server.",mcp,"")
    flows="""<section><h1>Two workflows</h1><p class="lede">The first thing every skill does is check which one applies.</p></section>
<section class="split"><div><h2>Existing project</h2><p>No new-project questionnaire. The requested scope decides how far the work goes.</p></div><ol><li>Inspect instructions, stack, components, tokens, themes, motion and uncommitted changes.</li><li>Record baseline behavior, screenshots, build and tests.</li><li>Plan using your own token names and installed libraries.</li><li>Make small presentation changes. Routes, data, authentication, payments and validation stay as they are.</li><li>Compare before and after, rerun tests, check responsive widths, keyboard and reduced motion.</li><li>Report what changed, what passed and what was not checked.</li></ol></section>
<section class="split"><div><h2>New project</h2><p>Questions only where the answer changes the result.</p></div><ol><li>Settle audience, goal, required features, platform and assets.</li><li>Compare two or three directions and choose one.</li><li>Define token roles, motion states and acceptance criteria.</li><li>Prototype the riskiest part, then build the real journeys.</li><li>Test and deliver with known limits.</li></ol></section>"""
    pages["workflows.html"]=("Workflows","How DesignTuneKit handles new and existing projects.",flows,"")
    demos=f"""<section><h1>Demonstrations</h1><p class="lede">Original sample projects, each with a before and after version written for this repository and checked by the same behavior tests. They show the kind of change the skills ask for; they are not recordings of agent runs. Their source is in the <a href="{GIT}/tree/main/demos">demos folder</a>.</p></section>
<section><h2>React application: design consistency</h2><p>Inline styles replaced with the app's existing tokens. State, handlers and form logic are unchanged.</p>{compare("react","React application","Seed library list and form",True)}</section>
<section><h2>Vue application</h2><p>A room booking app restyled with its own purple brand tokens. The script block is byte-identical.</p>{compare("vue","Vue application","Room booking list",True)}</section>
<section><h2>Svelte application</h2><p>A reading tracker tuned in its theme file, light and dark. The component is unchanged.</p>{compare("svelte","Svelte application","Reading tracker",True)}</section>
<section><h2>Dashboard: visual upgrade</h2><p>CSS only. Markup and JavaScript are byte-identical.</p>{compare("dashboard","Task dashboard","Project task board",True)}</section>
<section><h2>Motion and scrolling</h2><p>Scroll reveals, a progress bar and press feedback added as a separate layer. Content stays visible without JavaScript and under reduced motion.</p><picture><source media="(prefers-reduced-motion: reduce)" srcset="assets/motion-still.png"><img src="assets/motion.gif" alt="Sections arriving as the field guide page scrolls" loading="lazy" width="720" height="540"></picture><p><a href="assets/motion-still.png">Still image</a></p></section>
<section><h2>Accessibility and responsiveness: minimal fix</h2><p>Labels, contrast, focus and a fluid width. The submit script is unchanged.</p>{compare("accessibility","Feedback form at 360px","Library feedback form")}</section>
<section><h2>New website</h2><p>A small studio site built from scratch with a working demonstration form.</p><img src="assets/new-site.png" alt="Pottery studio home page" loading="lazy" width="960" height="720"></section>
<section><h2>Product video planning</h2><p>A timecoded plan for a 15 second product video. No video is generated: the toolkit supplies production guidance.</p><p><a href="{GIT}/blob/main/demos/video-plan/PLAN.md">Read the plan</a></p></section>"""
    pages["demos.html"]=("Demonstrations","Before and after results on original sample projects.",demos,"")
    agents_table="".join(f"<tr><th scope='row'>{a}</th><td>{b}</td><td>{c}</td></tr>" for a,b,c in [("Claude Code 2.1.331","Verified with real tasks","Verified"),("Codex CLI 0.180.0","Verified with real tasks","Verified"),("Cursor","Not tested; installer writes to .agents/skills","Not verified"),("GitHub Copilot","Not tested; installer writes to .agents/skills","Documented configuration; not tested"),("Gemini CLI","Not tested; installer writes to .agents/skills","Documented configuration; not tested")])
    prompts=["Improve my existing dashboard's hierarchy and spacing. Keep the brand, data and routes.","Add restrained scroll motion to this landing page using what is already installed.","Fix the keyboard and mobile problems on this form without redesigning it.","Build a new website for a small clinic. Ask me only what you need.","Plan a 20 second product video for this app and list the assets I need."]
    docs=f"""<section><h1>Documentation</h1><p><a href="#usage">Usage</a> · <a href="#compatibility">Compatibility</a> · <a href="#troubleshooting">Troubleshooting</a> · <a href="#privacy">Privacy and security</a> · <a href="#changelog">Changelog</a> · <a href="#about">About</a></p></section>
<section id="usage"><h2>Usage examples</h2>{"".join(command(p) for p in prompts)}</section>
<section id="compatibility"><h2>Compatibility</h2><p>"Verified" means the agent ran new-website and existing React, Vue and Svelte tasks on Windows and the output was checked in a browser, one run each. Both Claude Code React results had a layout flaw, and agents do not always pick a skill or call a connected server. The <a href="{GIT}#compatibility">README</a> has the details.</p><div class="scroll" tabindex="0"><table><tr><th scope="col">Agent</th><th scope="col">Skills</th><th scope="col">Local MCP</th></tr>{agents_table}</table></div></section>
<section id="troubleshooting"><h2>Troubleshooting</h2><h3>The installer fails to start</h3><p>Check <code>node --version</code>; it needs 22.20 or newer.</p><h3>Skills do not appear</h3><p>Run <code>npx skills list</code>, confirm you installed in the folder your agent opened, and restart the agent.</p><h3>The server does not connect</h3><p>Use absolute paths to the virtual environment's Python and to <code>run_server.py</code>. Running the server by hand shows no output because it waits for a client.</p><h3>Python or SQLite error</h3><p>Python 3.11 or newer with SQLite FTS5 is required.</p></section>
<section id="privacy"><h2>Privacy and security</h2><p>The server runs locally, opens no network connection while serving, writes no files and collects no telemetry. Project scanning is opt-in and limited to one folder, with secrets and backend folders excluded. The exclusions are best effort, so do not point it at sensitive directories.</p><p>Your AI agent is a separate product. It may send what it reads to its model provider under that provider's terms. The third-party skills installer has its own telemetry; set <code>DISABLE_TELEMETRY=1</code> to turn it off.</p><p>Anything installed locally can be read by whoever has the machine, including these skills and the server code.</p></section>
<section id="changelog"><h2>Changelog</h2><h3>1.1.0</h3><p>First public release: {len(skills)} self-contained skills with existing-project workflows, local MCP server, demonstrations and this website.</p></section>
<section id="about"><h2>About</h2><p>DesignTuneKit is maintained by <a href="https://github.com/shobhit-pixel">shobhit-pixel</a> and released under the MIT license. Issues and contributions are welcome on <a href="{GIT}">GitHub</a>.</p></section>"""
    pages["docs.html"]=("Documentation","Usage, compatibility, troubleshooting, privacy and changelog.",docs,"")
    for name,(title,description,body,extra) in pages.items():
        (out/name).write_text(page(name,title,description,body,extra),encoding="utf-8",newline="\n")
    (out/".nojekyll").write_text("")
    print(f"Built {len(pages)} pages with {len(skills)} skills into {out}")

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--root",type=Path,default=Path(__file__).resolve().parents[1])
    p.add_argument("--out",type=Path)
    a=p.parse_args()
    build(a.root,a.out or a.root/"site"/"_out")
