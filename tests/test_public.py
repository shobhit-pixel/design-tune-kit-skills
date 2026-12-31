import json,re,subprocess,sys,tempfile,unittest
from pathlib import Path
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from creative_intelligence.repository import Repository

class SkillTests(unittest.TestCase):
    def skills(self):return sorted((ROOT/"skills").glob("*/SKILL.md"))
    def test_specification_metadata(self):
        self.assertEqual(len(self.skills()),34)
        for path in self.skills():
            text=path.read_text(encoding="utf-8");front=text.split("---",2)[1]
            name=re.search(r"^name: (.+)$",front,re.M).group(1)
            self.assertEqual(name,path.parent.name);self.assertRegex(name,r"^[a-z0-9]+(-[a-z0-9]+)*$");self.assertLessEqual(len(name),64)
            description=json.loads(re.search(r"^description: (.+)$",front,re.M).group(1))
            self.assertTrue(0<len(description)<=1024)
            self.assertLess(len(text.splitlines()),500)
    def test_every_skill_handles_existing_projects_standalone(self):
        for path in self.skills():
            text=path.read_text(encoding="utf-8")
            self.assertIn("### In an existing project",text,path.parent.name)
            self.assertIn("This skill works on its own",text)
            for link in re.findall(r"\]\(([^)]+)\)",text):self.assertTrue((path.parent/link).is_file(),link)
            self.assertNotRegex(text,"get_research_coverage|recommend_creative_references|get_reference_application")
    def test_references_current(self):
        subprocess.run([sys.executable,str(ROOT/"scripts/sync_skill_references.py"),"--check"],check=True,capture_output=True)
    def test_installer_script(self):
        with tempfile.TemporaryDirectory() as d:
            run=lambda *a:subprocess.run([sys.executable,str(ROOT/"scripts/install_skills.py"),"claude","--project",d,*a],check=True,capture_output=True,text=True).stdout
            run("--only","gsap")
            self.assertFalse((Path(d)/".claude").exists())
            run("--only","gsap","--apply");self.assertTrue((Path(d)/".claude/skills/gsap/references/existing-projects.md").is_file())
            self.assertIn("SKIP",run("--only","gsap","--apply"))

class VersionTests(unittest.TestCase):
    def test_one_version_everywhere(self):
        read=lambda p:(ROOT/p).read_text(encoding="utf-8")
        version=re.search(r'^version = "([^"]+)"',read("pyproject.toml"),re.M).group(1)
        self.assertIn(f'__version__ = "{version}"',read("src/creative_intelligence/__init__.py"))
        for path in (ROOT/"skills").glob("*/SKILL.md"):
            self.assertIn(f'version: "{version}"',path.read_text(encoding="utf-8"),path.parent.name)
        self.assertEqual(re.search(r"^## (\S+)",read("CHANGELOG.md"),re.M).group(1),version)
        self.assertTrue(read(f"docs/releases/v{version}.md").startswith(f"# DesignTuneKit {version}"))
        self.assertIn(f"<h3>{version}</h3>",read("site/build.py"))

class PublicBoundaryTests(unittest.TestCase):
    def test_no_research_modules_or_identifiers(self):
        for name in ("src/creative_intelligence/research.py","src/creative_intelligence/research_tools.py","references/source-registry.json","AGENTS.md"):
            self.assertFalse((ROOT/name).exists(),name)
        repo=Repository()
        self.assertEqual(repo.sources,{})
        self.assertTrue(all(not e.sources for e in repo.entries.values()))
        self.assertFalse((ROOT/"data").exists())
        self.assertFalse(hasattr(repo,"coverage"))
        self.assertEqual(len(repo.entries),47);repo.close()

class ProtocolTests(unittest.IsolatedAsyncioTestCase):
    async def test_public_server(self):
        params=StdioServerParameters(command=sys.executable,args=[str(ROOT/"run_server.py")])
        async with stdio_client(params) as (read,write):
            async with ClientSession(read,write) as session:
                await session.initialize()
                tools=(await session.list_tools()).tools;names={t.name for t in tools}
                self.assertEqual(len(names),22)
                self.assertFalse(names&{"recommend_creative_references","get_research_coverage","get_reference_application","get_license_information"})
                self.assertTrue(all(t.annotations.readOnlyHint for t in tools))
                async def call(tool,args):
                    r=await session.call_tool(tool,args);self.assertFalse(r.isError,r.content)
                    return r.structuredContent or json.loads(r.content[0].text)
                found=await call("search_knowledge",{"query":"reduced motion","limit":3});self.assertTrue(found["results"])
                entry=await call("get_knowledge_entry",{"id":"scroll-story-gsap"});self.assertEqual(entry["provenance"],[])
                profile=await call("analyze_project_snapshot",{"snapshot":{"files":[{"path":"a.css","content":":root{--brand:#123456}"}]}})
                await call("plan_project_enhancement",{"profile":profile,"request":{"goal":"Polish the page"}})
                prompt=await session.get_prompt("creative_production",{"brief":"A site"})
                self.assertNotIn("get_research_coverage",prompt.messages[0].content.text)
                self.assertFalse(any("coverage" in str(r.uri) for r in (await session.list_resources()).resources))
if __name__=="__main__":unittest.main()
