"""Install a built wheel into a fresh environment outside this repository and call every MCP tool.

usage: python scripts/wheel_smoke.py PATH_TO_WHEEL_OR_DIRECTORY
Needs network access once, to install the wheel's two dependencies.
"""
import asyncio,json,os,shutil,subprocess,sys,tempfile,venv
from pathlib import Path
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client

TOOLS={"analyze_current_project","analyze_project_snapshot","compare_implementation_approaches","compare_project_profiles",
 "get_accessibility_guidance","get_animation_recipe","get_browser_compatibility","get_component_implementation",
 "get_design_system_guidance","get_knowledge_entry","get_motion_system_guidance","get_performance_guidance",
 "get_related_knowledge","get_source_provenance","get_video_production_workflow","plan_project_enhancement",
 "search_animation_patterns","search_code_examples","search_design_patterns","search_knowledge",
 "search_prompt_templates","search_video_techniques"}
BRAND="#1f6f5c"
EXISTING={"package.json":json.dumps({"name":"sample","dependencies":{"react":"^19.0.0"}}),
 "src/theme.css":":root{--brand:%s;--space:16px}\n.button{color:var(--brand);border-radius:8px;transition:transform .2s}\n"%BRAND,
 "src/App.jsx":"export default function App(){return <button className='button'>Save</button>}\n"}
NEW={"index.html":"<!doctype html><html lang='en'><title>Draft</title><h1>Draft</h1></html>\n"}

def check(name,condition):
    if not condition:raise AssertionError(name)

async def session_for(command,project,used):
    params=StdioServerParameters(command=command,args=["--project-root",str(project)] if project else [],cwd=str(project or Path(command).parent))
    async with stdio_client(params) as (read,write):
        async with ClientSession(read,write) as session:
            await session.initialize()
            names={t.name for t in (await session.list_tools()).tools};check(f"tool list: {names^TOOLS}",names==TOOLS)
            async def call(tool,args,expect_error=False):
                result=await session.call_tool(tool,args)
                check(f"{tool} {'should fail' if expect_error else 'failed'}: {result.content}",bool(result.isError)==expect_error)
                if expect_error:return None
                used.add(tool);return result.structuredContent or json.loads(result.content[0].text)
            if project is None:
                await call("analyze_current_project",{},expect_error=True);return
            await exercise(call,project)

async def exercise(call,project):
    async def found(tool,args=None):
        page=await call(tool,args or {});check(f"{tool} returned nothing",page["results"]);return page["results"]
    hits=await found("search_knowledge",{"query":"reduced motion"})
    for tool in ("search_design_patterns","search_animation_patterns","search_video_techniques","search_prompt_templates","get_design_system_guidance",
                 "get_motion_system_guidance","get_video_production_workflow","get_accessibility_guidance","get_performance_guidance"):
        await found(tool)
    examples=await found("search_code_examples")
    with_code=(await call("get_knowledge_entry",{"id":examples[0]["id"]}))["entry"]
    code=await call("get_component_implementation",{"example_id":with_code["examples"][0]["id"]});check("example has code",code["code"].strip())
    motion=(await found("search_animation_patterns"))[0]["id"]
    check("recipe has motion spec",(await call("get_animation_recipe",{"id":motion}))["entry"]["animation"])
    first=hits[0]["id"]
    for tool in ("get_browser_compatibility","get_source_provenance"):
        check(f"{tool} returns the entry",(await call(tool,{"id":first}))["entry"]["id"]==first)
    await call("compare_implementation_approaches",{"entry_ids":[first,motion if motion!=first else hits[1]["id"]]})
    await call("get_related_knowledge",{"id":first})
    await call("get_knowledge_entry",{"id":"no-such-entry"},expect_error=True)
    current=await call("analyze_current_project",{})
    files=[{"path":p.relative_to(project).as_posix(),"content":p.read_text(encoding="utf-8")} for p in sorted(project.rglob("*")) if p.is_file()]
    snapshot=await call("analyze_project_snapshot",{"snapshot":{"files":files}})
    request={"goal":"Polish the interface and keep the brand"}
    plan=await call("plan_project_enhancement",{"profile":current,"request":request});check("plan is not empty",plan)
    compared=await call("compare_project_profiles",{"before":current,"after":snapshot,"request":request});check("same files show no token drift",compared["token_changes"]==[])
    if (project/"src/theme.css").exists():
        check("existing framework detected","React" in current["frameworks"]);check("brand token detected",BRAND in json.dumps(current))

def main():
    wheel=Path(sys.argv[1]).resolve()
    if wheel.is_dir():
        wheels=list(wheel.glob("*.whl"));check(f"expected one wheel in {wheel}",len(wheels)==1);wheel=wheels[0]
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp:
        temp=Path(temp);env=temp/"env";venv.create(env,with_pip=True)
        bin_dir=env/("Scripts" if os.name=="nt" else "bin");python=bin_dir/("python.exe" if os.name=="nt" else "python")
        clean={k:v for k,v in os.environ.items() if k!="PYTHONPATH"}
        subprocess.run([str(python),"-m","pip","install","--quiet",str(wheel)],check=True,cwd=temp,env=clean)
        where=subprocess.run([str(python),"-I","-c","import creative_intelligence as c;print(c.__file__)"],check=True,cwd=temp,capture_output=True,text=True).stdout.strip()
        check(f"package must come from the installed wheel, not {where}",env.resolve() in Path(where).resolve().parents)
        command=shutil.which("design-tune-kit",path=str(bin_dir));check("design-tune-kit command installed",command)
        projects={}
        for name,files in (("existing",EXISTING),("new",NEW)):
            for relative,content in files.items():
                target=temp/name/relative;target.parent.mkdir(parents=True,exist_ok=True);target.write_text(content,encoding="utf-8")
            projects[name]=temp/name
        async def run():
            await session_for(command,None,set())
            for name,project in projects.items():
                used=set();await session_for(command,project,used)
                check(f"{name}: tools not exercised: {TOOLS-used}",used==TOOLS)
                print(f"PASS: {name} project, all {len(used)} tools called from the installed wheel")
        asyncio.run(run())
if __name__=="__main__":main()
