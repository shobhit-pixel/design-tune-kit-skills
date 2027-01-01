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

CHAT_PROMPT="Use the attached DesignTuneKit public reference for this task. Start with master-creative-production, select relevant specialist skills and read their references as needed. If an existing project is provided, inspect it first and preserve its behavior and design tokens unless I explicitly request a redesign. Report only checks you actually performed. Do not claim an installation or MCP connection unless it is verified."

def build_chat_guide(root:Path):
    """Bundle only the published skill Markdown and its references for chat-only use."""
    primary=sorted((root/"skills").glob("*/SKILL.md"))
    refs={}
    for path in sorted((root/"skills").glob("*/references/**/*.md")):
        content=path.read_text(encoding="utf-8")
        refs.setdefault(content,[]).append(path.relative_to(root).as_posix())
    lines=["# DesignTuneKit — Chat-compatible public skill reference","",f"Source: {GIT}","License: MIT (included below)","",
           "## Use without a terminal","",
           "Attach this file to an AI chat and send the following prompt:","","> "+CHAT_PROMPT,"",
           f"This file contains all {len(primary)} public skills and {sum(map(len,refs.values()))} reference paths ({len(refs)} unique reference documents).",
           "This is a task-specific reference, not a permanent installation. Chat-only users may need to provide files or screenshots. Local MCP tools require a separately installed server and compatible client; agent and model pricing may differ.","",
           "## Skill index",""]
    lines.extend(f"- `{path.relative_to(root).as_posix()}`" for path in primary)
    lines.extend(["","## Public skill instructions",""])
    for path in primary:
        lines.extend([f"### {path.relative_to(root).as_posix()}","",path.read_text(encoding="utf-8").rstrip(),"","---",""])
    lines.extend(["## Public supporting references","","Identical public reference files appear once; all original paths are listed.",""])
    for i,(content,paths) in enumerate(refs.items(),1):
        lines.extend([f"### Reference {i}: {Path(paths[0]).name}","",*["- `"+p+"`" for p in paths],"",content.rstrip(),"","---",""])
    lines.extend(["## License","",(root/"LICENSE").read_text(encoding="utf-8").rstrip(),""])
    return "\n".join(lines)

def command(text,label="Copy"):
    wide="" if label=="Copy" else " wide"  # a long button label gets its own line on narrow screens
    return f'<div class="cmd{wide}"><pre tabindex="0">{esc(text)}</pre><button type="button" class="btn btn-comet" data-copy="" data-label="{label}">{label}</button></div>'

NAV=[("index.html","Home"),("start.html","Get started"),("skills.html","Skills"),("mcp.html","MCP"),("workflows.html","Workflows"),("docs.html","Docs")]
def page(name,title,description,body,extra=""):
    current=' aria-current="page"'
    nav="".join(f'<a href="{h}"{current if h==name else ""}>{t}</a>' for h,t in NAV)
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)} | DesignTuneKit</title><meta name="description" content="{esc(description)}">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; frame-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self'; base-uri 'none'; form-action 'none'">
<link rel="icon" href="assets/logo.svg" type="image/svg+xml"><link rel="stylesheet" href="style.css"><link rel="stylesheet" href="buttons.css"></head>
<body data-page="{name.removesuffix(".html")}"><a class="skip" href="#main">Skip to content</a><div class="reading-progress" aria-hidden="true"></div>
<header class="top"><div class="wrap"><a class="brand" href="index.html"><svg class="logo" viewBox="0 0 64 64" width="34" height="34" aria-hidden="true"><rect width="64" height="64" rx="14" fill="#14213d"/><path d="M14 20h36M14 32h36M14 44h36" stroke="#5b6b8c" stroke-width="4" stroke-linecap="round"/><circle class="k1" cx="40" cy="20" r="6" fill="#ffb23f"/><circle class="k2" cx="24" cy="32" r="6" fill="#7aa2ff"/><circle class="k3" cx="36" cy="44" r="6" fill="#f4f6fb"/></svg><span>DesignTuneKit</span></a><nav aria-label="Main">{nav}<a href="{GIT}">GitHub ↗</a></nav><button type="button" id="theme" aria-label="Dark theme"><span class="knob" aria-hidden="true"><svg viewBox="0 0 24 24" width="18" height="18"><mask id="bite"><rect width="24" height="24" fill="#fff"/><circle class="bite" cx="30" cy="2" r="9" fill="#000"/></mask><circle class="disc" cx="12" cy="12" r="5" fill="currentColor" mask="url(#bite)"/><g class="rays" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M12 1.5v3M12 19.5v3M1.5 12h3M19.5 12h3M4.6 4.6l2.1 2.1M17.3 17.3l2.1 2.1M4.6 19.4l2.1-2.1M17.3 6.7l2.1-2.1"/></g></svg></span></button></div></header>
<main id="main" class="wrap">
{body}
</main>
<footer><p class="giant" aria-hidden="true"></p><div class="wrap footer-inner"><div><a class="brand" href="index.html"><img src="assets/logo.svg" alt="" width="32" height="32">DesignTuneKit</a><p>Free and open source. Runs on your computer. No analytics or third-party requests.</p></div><div><a href="start.html">Get started</a> · <a href="skills.html">Skills</a> · <a href="docs.html#privacy">Privacy</a> · <a href="{GIT}">Source ↗</a></div></div></footer>
<p id="copy-status" role="status" class="skip"></p>
{extra}<script src="app.js"></script><script src="fx.js"></script></body></html>
"""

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
    (out/"assets").mkdir()
    shutil.copy2(root/"assets"/"logo.svg",out/"assets"/"logo.svg")
    for name in ("style.css","app.js","fx.js"):shutil.copy2(src/name,out/name)
    shutil.copy2(root/"examples"/"web"/"button-effects.css",out/"buttons.css")  # the same file the kit teaches from
    pages={}
    half=(len(skills)+1)//2
    river=["".join(f'<a href="skills.html#{s["name"]}">{s["name"]}</a>' for s in row) for row in (skills[:half],skills[half:])]
    home=f"""<section class="hero split"><div class="hero-copy">
<p class="eyebrow"><span class="signal-dot"></span> OPEN-SOURCE CREATIVE TOOLKIT</p>
<h1>Tune the design <br>you have. <span>Build the one <br>you don't.</span></h1>
<p class="lede">{len(skills)} design, frontend and motion skills for AI coding agents. Improve an existing app or build something original, without losing the project's identity.</p>
{command(f"npx skills add {REPO}")}
<p><a class="secondary-link" href="start.html#chat">Using ChatGPT or another AI chat? No terminal needed →</a></p>
<div class="hero-actions"><a class="button btn btn-aurora" href="start.html">Get started <span aria-hidden="true">↗</span></a><a class="secondary-link btn btn-pulse" href="skills.html">Explore the skills <span aria-hidden="true">→</span></a></div>
</div>
<div class="hero-visual">
<div class="orbit orbit-one" aria-hidden="true"></div><div class="orbit orbit-two" aria-hidden="true"></div>
<div class="stage" data-project="studio" data-state="tuned">
<div class="stage-head"><span class="window-dots" aria-hidden="true"><i></i><i></i><i></i></span><span class="stage-title">Design adaptation / live demo</span></div>
<div class="stage-body">
<div class="choices" role="group" aria-label="Example project identity"><button type="button" data-set="project:studio" aria-pressed="true">Task tool</button><button type="button" data-set="project:bakery" aria-pressed="false">Bakery</button><button type="button" data-set="project:monitor" aria-pressed="false">Server monitor</button></div>
<div class="preview-shell"><div class="mock"><p class="title">Today</p><ul><li><span>Review</span><span>09:00</span></li><li><span>Prepare</span><span>11:30</span></li><li><span>Publish</span><span>16:00</span></li></ul><span class="act">Add item</span></div><div class="token-tray" aria-hidden="true"><i></i><i></i><i></i><span>Project tokens</span></div></div>
<div class="choices state-choices" role="group" aria-label="Show before or after tuning"><button type="button" data-set="state:before" aria-pressed="false">Before</button><button type="button" data-set="state:tuned" aria-pressed="true">Tuned</button></div>
</div>
</div>
<p class="visual-caption">Try each identity. Same structure, different type, colors and radius.</p>
</div></section>
<section class="metric-band" aria-label="Toolkit overview"><a href="skills.html"><strong>{len(skills)}</strong><span>Agent skills</span></a><a href="mcp.html"><strong>22</strong><span>Local MCP tools</span></a><a href="workflows.html"><strong>2</strong><span>Creative workflows</span></a><a href="docs.html#privacy"><strong>Free</strong><span>No toolkit API bill</span></a></section>
<section class="split adaptation"><div><h2>Your tokens stay the source of truth.</h2><p>Before proposing a change, the skills have the agent read what is already there: framework, components, color and type tokens, motion library, themes and the commands that test the app.</p><p><a class="text-link" href="workflows.html">See both workflows <span aria-hidden="true">→</span></a></p></div>
<div class="layers" aria-hidden="true"><div>Your code and behavior</div><div>Your tokens and components</div><div>The tune-up</div></div></section>
<section class="skill-river"><h2>{len(skills)} skills, one command.</h2><div class="marquee"><div class="marquee-track">{river[0]}</div></div><div class="marquee reverse"><div class="marquee-track">{river[1]}</div></div></section>
<section class="story"><h2>Tuned in four moves.</h2><div class="story-steps">
<div class="story-step active" data-step="1"><h3>Inspect</h3><p>The agent reads the stack, components, tokens, themes and motion you already have.</p></div>
<div class="story-step" data-step="2"><h3>Plan</h3><p>The plan uses your own token names and installed libraries, inside the scope you asked for.</p></div>
<div class="story-step" data-step="3"><h3>Tune</h3><p>Small presentation changes. Routes, data, authentication, payments and validation stay as they are.</p></div>
<div class="story-step" data-step="4"><h3>Verify</h3><p>Before and after are compared, tests rerun, and anything not checked is reported.</p></div></div>
<div class="story-visual" aria-hidden="true"><div class="story-screen" data-step="1"><div class="story-bar"><i></i></div><div class="story-ui"><b></b><s></s><s></s><s></s><em></em></div><div class="story-tokens"><i></i><i></i><i></i><i></i></div><div class="story-checks"><span>Behavior</span><span>Contrast</span><span>Reduced motion</span></div><div class="story-scan"></div></div><p>Illustration of the existing-project workflow.</p></div></section>
<section class="pathways"><h2>Choose how you work.</h2><div class="cols"><a class="panel path-card" href="skills.html"><span class="path-icon" aria-hidden="true">✳</span><h3>Skills alone</h3><p>Plain Markdown with bundled references. No Python, no server.</p><span class="card-link">Explore skills →</span></a><a class="panel path-card" href="mcp.html"><span class="path-icon" aria-hidden="true">⌘</span><h3>Plus the local server</h3><p>Project scanning, enhancement planning, drift comparison and offline guidance over stdio.</p><span class="card-link">Explore MCP →</span></a><a class="panel path-card" href="start.html"><span class="path-icon" aria-hidden="true">↗</span><h3>No DesignTuneKit bill</h3><p>No API key, account or paid hosting. Your AI agent and its model keep their own pricing and data policies.</p><span class="card-link">Get started →</span></a></div></section>
<section class="closing"><h2>Start tuning.</h2><p class="lede">Install the skills, then ask your agent to improve what you have.</p><div class="closing-actions"><a class="btn btn-orbs" href="start.html">Set up your agent</a><a class="btn btn-rise" href="docs.html">Read the docs</a></div></section>"""
    pages["index.html"]=("Design that adapts to your project","Agent skills and a local MCP server that adapt design and motion to existing projects.",home,"")
    data={"repo":REPO,"server":server_commands(),"agents":mcp_commands()}
    options="".join(f'<option value="{k}">{v}</option>' for k,v in AGENTS.items())
    start=f"""<section class="page-intro setup-intro"><p class="eyebrow">SETUP</p><h1>Get started</h1><p class="lede">Pick your agent, operating system and setup. Skills need Node.js 22.20 or newer for the installer. The optional server needs Python 3.11 or newer and Git.</p>
<p>Using regular AI chat rather than a coding agent? <a href="start.html#chat">Use the downloadable chat reference</a>.</p>
<div id="guide"><div class="filters"><label>AI agent<select id="g-agent">{options}</select></label><label>Operating system<select id="g-os"><option value="windows">Windows (PowerShell)</option><option value="macos">macOS</option><option value="linux">Linux</option></select></label><label>Setup<select id="g-mode"><option value="skills">Skills only</option><option value="mcp">Skills and local MCP server</option></select></label></div>
<h2>1. Install the skills</h2><div class="cmd"><pre id="cmd-skills" tabindex="0"></pre><button type="button" class="btn btn-comet" data-copy="">Copy</button></div>
<p>Run it in your project folder. Add <code>--global</code> to install for your user account instead.</p><p><strong>Check:</strong> <span id="verify-skills"></span></p>
<div id="mcp-steps" hidden><h2>2. Install the local server</h2><div class="cmd"><pre id="cmd-server" tabindex="0"></pre><button type="button" class="btn btn-comet" data-copy="">Copy</button></div>
<h2>3. Register it with your agent</h2><div id="mcp-config"><p>Run this inside the cloned folder.</p><div class="cmd"><pre id="cmd-mcp" tabindex="0"></pre><button type="button" class="btn btn-comet" data-copy="">Copy</button></div><p id="mcp-note"></p></div>
<p id="mcp-none" hidden>We have not verified a current MCP configuration for this agent, so none is shown. Follow its own documentation for a local stdio server with the Python path and <code>run_server.py</code>.</p>
<p><strong>Check:</strong> ask your agent to call <code>search_knowledge</code> for "reduced motion".</p></div></div>
<noscript><p>Enable JavaScript for the interactive guide, or run:</p>{command(f"npx skills add {REPO}")}</noscript></section>
<section id="chat" class="panel"><h2>Use in an AI chat — no terminal needed</h2><p>Regular ChatGPT or another chat app may not be able to run <code>npx</code> or access a newly published GitHub repository through search. Download the complete public reference, attach it to your chat and paste the prompt below. This is reference-based use, not native skill installation or a connected MCP server.</p><p><a class="button btn btn-aurora" href="chat-guide.md" download>Download chat reference</a> <a class="text-link" href="{GIT}/blob/main/skills/master-creative-production/SKILL.md">Read the entry skill ↗</a></p>{command(CHAT_PROMPT,"Copy chat prompt")}<p>For supported ChatGPT workspaces, use the native Skills upload interface instead. Availability depends on your account and workspace settings.</p></section>
<section><h2>Update and remove</h2>{command("npx skills update")}{command("npx skills list")}{command("npx skills remove")}<p>The remove command lets you choose which skills to take out.</p></section>"""
    guide_json=json.dumps(data).replace("<","\\u003c")
    pages["start.html"]=("Get started","Tested installation commands for skills and the optional local MCP server.",start,f'<script type="application/json" id="guide-data">{guide_json}</script>\n')
    cards="".join(f"""<article class="panel skill" id="{s['name']}" data-name="{s['name']}" data-category="{s['category']}" data-search="{esc((s['name']+' '+s['title']+' '+s['description']).lower())}">
<span class="tag">{CATEGORIES[s['category']]}</span><h3>{s['name']}</h3><p>{esc(s['description'])}</p>
<details><summary>In an existing project</summary><ul>{"".join(f"<li>{esc(x)}</li>" for x in s['existing'])}</ul></details>
{command(f"npx skills add {REPO} --skill {s['name']}")}
<div class="skill-actions"><button type="button" class="btn btn-bloom" data-copy="{esc(EXAMPLES[s['category']].format(n=s['name']))}" data-label="Copy example prompt">Copy example prompt</button>
<a href="{GIT}/blob/main/skills/{s['name']}/SKILL.md">Read the skill</a></div></article>""" for s in skills)
    explorer=f"""<section class="page-intro explorer-intro"><p class="eyebrow">{len(skills)} SKILLS</p><h1>Skill explorer</h1><p class="lede">The agent filter changes the install command. Every skill is plain Markdown in the open Agent Skills format, so none is limited to one agent.</p>
{command(f"npx skills add {REPO} --skill '*'","Copy install-all command")}
<div class="filters"><label>Search<input type="search" id="q" placeholder="motion, contrast, video"></label><label>Category<select id="category"><option value="">All categories</option>{"".join(f'<option value="{k}">{v}</option>' for k,v in CATEGORIES.items())}</select></label><label>Install for<select id="agent"><option value="">Ask during install</option>{options}</select></label></div>
<p id="count" role="status">{len(skills)} skills</p><h2 class="sr">Skills</h2><div class="cols" id="skills" data-repo="{REPO}">{cards}</div></section>"""
    pages["skills.html"]=("Skill explorer","Browse, search and install DesignTuneKit skills.",explorer,"")
    tools=[("Guidance","search_knowledge, get_knowledge_entry, get_related_knowledge"),("Design and code","search_design_patterns, search_code_examples, get_component_implementation, get_design_system_guidance, compare_implementation_approaches"),("Motion","search_animation_patterns, get_animation_recipe, get_motion_system_guidance"),("Video and prompts","search_video_techniques, search_prompt_templates, get_video_production_workflow"),("Quality and rights","get_accessibility_guidance, get_performance_guidance, get_browser_compatibility, get_source_provenance"),("Existing projects","analyze_project_snapshot, analyze_current_project, plan_project_enhancement, compare_project_profiles")]
    tool_row=lambda a,b:f"<tr role='row'><th scope='row' role='rowheader'>{a}</th><td role='cell' class='chips'>{' '.join(f'<code>{n}</code>' for n in b.split(', '))}</td></tr>"
    mcp=f"""<section class="page-intro"><p class="eyebrow">22 READ-ONLY TOOLS</p><h1>Local MCP server</h1><p class="lede">A read-only stdio server with a bundled offline knowledge base. Your agent makes the file changes with its own tools.</p><p><a class="button btn btn-aurora" href="start.html">Install it</a></p></section>
<section><h2>Tools</h2><div class="scroll stack" tabindex="0"><table role="table"><tr role="row"><th scope="col" role="columnheader">Group</th><th scope="col" role="columnheader">Tools</th></tr>{"".join(tool_row(a,b) for a,b in tools)}</table></div>
<p>Prompts: <code>creative_production</code>, <code>motion_implementation</code>, <code>product_video</code>, <code>existing_project_tuning</code>. Resources: <code>creative://workflow</code>, <code>creative://existing-project-workflow</code>, <code>creative://entry/{{id}}</code>.</p></section>
<section><h2>Scanning one project</h2><p>Scanning is off unless you start the server with a project folder. It reads only eligible frontend files, skips secrets, hidden files and backend folders, and returns a profile rather than file contents.</p>{command("claude mcp add --scope local --transport stdio design-tune-kit -- /path/to/.venv/bin/python /path/to/run_server.py --project-root /path/to/your/project")}</section>"""
    pages["mcp.html"]=("MCP documentation","Tools, prompts and project scanning for the DesignTuneKit local server.",mcp,"")
    flows="""<section class="page-intro"><p class="eyebrow">NEW OR EXISTING</p><h1>Two workflows</h1><p class="lede">The first thing every skill does is check which one applies.</p></section>
<section class="split"><div><h2>Existing project</h2><p>No new-project questionnaire. The requested scope decides how far the work goes.</p></div><ol class="timeline"><li>Inspect instructions, stack, components, tokens, themes, motion and uncommitted changes.</li><li>Record baseline behavior, screenshots, build and tests.</li><li>Plan using your own token names and installed libraries.</li><li>Make small presentation changes. Routes, data, authentication, payments and validation stay as they are.</li><li>Compare before and after, rerun tests, check responsive widths, keyboard and reduced motion.</li><li>Report what changed, what passed and what was not checked.</li></ol></section>
<section class="split"><div><h2>New project</h2><p>Questions only where the answer changes the result.</p></div><ol class="timeline"><li>Settle audience, goal, required features, platform and assets.</li><li>Compare two or three directions and choose one.</li><li>Define token roles, motion states and acceptance criteria.</li><li>Prototype the riskiest part, then build the real journeys.</li><li>Test and deliver with known limits.</li></ol></section>"""
    pages["workflows.html"]=("Workflows","How DesignTuneKit handles new and existing projects.",flows,"")
    agents_table="".join(f"<tr role='row'><th scope='row' role='rowheader'>{a}</th><td role='cell' data-label='Skills'>{b}</td><td role='cell' data-label='Local MCP'>{c}</td></tr>" for a,b,c in [("Claude Code 2.1.331","Verified with real tasks","Verified"),("Codex CLI 0.180.0","Verified with real tasks","Verified"),("Cursor","Not tested; installer writes to .agents/skills","Not verified"),("GitHub Copilot","Not tested; installer writes to .agents/skills","Documented configuration; not tested"),("Gemini CLI","Not tested; installer writes to .agents/skills","Documented configuration; not tested")])
    prompts=["Improve my existing dashboard's hierarchy and spacing. Keep the brand, data and routes.","Add restrained scroll motion to this landing page using what is already installed.","Fix the keyboard and mobile problems on this form without redesigning it.","Build a new website for a small clinic. Ask me only what you need.","Plan a 20 second product video for this app and list the assets I need."]
    docs=f"""<section class="page-intro"><p class="eyebrow">REFERENCE</p><h1>Documentation</h1><p class="jump"><a href="#usage">Usage</a><a href="#compatibility">Compatibility</a><a href="#troubleshooting">Troubleshooting</a><a href="#privacy">Privacy and security</a><a href="#changelog">Changelog</a><a href="#about">About</a></p></section>
<section id="usage"><h2>Usage examples</h2>{"".join(command(p) for p in prompts)}</section>
<section id="compatibility"><h2>Compatibility</h2><p>"Verified" means the agent ran new-website and existing React, Vue and Svelte tasks on Windows and the output was checked in a browser, one run each. Both Claude Code React results had a layout flaw, and agents do not always pick a skill or call a connected server. The <a href="{GIT}#compatibility">README</a> has the details.</p><div class="scroll stack" tabindex="0"><table role="table"><tr role="row"><th scope="col" role="columnheader">Agent</th><th scope="col" role="columnheader">Skills</th><th scope="col" role="columnheader">Local MCP</th></tr>{agents_table}</table></div></section>
<section id="troubleshooting"><h2>Troubleshooting</h2><h3>The installer fails to start</h3><p>Check <code>node --version</code>; it needs 22.20 or newer.</p><h3>Skills do not appear</h3><p>Run <code>npx skills list</code>, confirm you installed in the folder your agent opened, and restart the agent.</p><h3>The server does not connect</h3><p>Use absolute paths to the virtual environment's Python and to <code>run_server.py</code>. Running the server by hand shows no output because it waits for a client.</p><h3>Python or SQLite error</h3><p>Python 3.11 or newer with SQLite FTS5 is required.</p></section>
<section id="privacy"><h2>Privacy and security</h2><p>The server runs locally, opens no network connection while serving, writes no files and collects no telemetry. Project scanning is opt-in and limited to one folder, with secrets and backend folders excluded. The exclusions are best effort, so do not point it at sensitive directories.</p><p>Your AI agent is a separate product. It may send what it reads to its model provider under that provider's terms. The third-party skills installer has its own telemetry; set <code>DISABLE_TELEMETRY=1</code> to turn it off.</p><p>Anything installed locally can be read by whoever has the machine, including these skills and the server code.</p></section>
<section id="changelog"><h2>Changelog</h2><h3>1.1.1</h3><p>This website has a new design with immersive motion, and no longer has a Demos page. A redesign made with the skills now keeps your typefaces, corners, spacing and palette unless you ask for a new identity. Website fixes for narrow screens, heading order and reduced motion.</p><h3>1.1.0</h3><p>First public release: {len(skills)} self-contained skills with existing-project workflows, local MCP server, demonstrations and this website.</p></section>
<section id="about"><h2>About</h2><p>DesignTuneKit is maintained by <a href="https://github.com/shobhit-pixel">shobhit-pixel</a> and released under the MIT license. Issues and contributions are welcome on <a href="{GIT}">GitHub</a>.</p></section>"""
    pages["docs.html"]=("Documentation","Usage, compatibility, troubleshooting, privacy and changelog.",docs,"")
    for name,(title,description,body,extra) in pages.items():
        (out/name).write_text(page(name,title,description,body,extra),encoding="utf-8",newline="\n")
    (out/"chat-guide.md").write_text(build_chat_guide(root),encoding="utf-8",newline="\n")
    (out/".nojekyll").write_text("")
    print(f"Built {len(pages)} pages with {len(skills)} skills into {out}")

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--root",type=Path,default=Path(__file__).resolve().parents[1])
    p.add_argument("--out",type=Path)
    a=p.parse_args()
    build(a.root,a.out or a.root/"site"/"_out")
