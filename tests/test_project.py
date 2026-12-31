import sys,json,tempfile,time,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from creative_intelligence.project import *
from pydantic import ValidationError

def file(path,content):return SnapshotFile(path=path,content=content)
def project(*files):return ProjectSnapshot(files=list(files))

class ProjectTests(unittest.TestCase):
 def setUp(self):
  self.snapshot=project(file("package.json",json.dumps({"dependencies":{"react":"19","vite":"7","tailwindcss":"4","motion":"12"}})),file("src/theme.css",":root{--brand:#126783;--font-family:Inter,sans-serif;--space:16px;--radius:8px;--motion-duration:180ms;} .dark{--brand:#aaddff;} @media(prefers-reduced-motion:reduce){*{transition:none;}}"),file("src/App.tsx","export default function App(){return <button className='bg-primary rounded-lg p-4'>Save</button>}"))
  self.profile=analyze(self.snapshot)
 def test_stack(self):
  self.assertIn("React",self.profile.frameworks);self.assertIn("Vite",self.profile.frameworks);self.assertIn("tailwindcss",self.profile.styling);self.assertIn("motion",self.profile.motion_libraries)
 def test_tokens(self):
  self.assertIn(("--brand","#126783","base"),[(t.name,t.value,t.theme) for t in self.profile.design_tokens]);self.assertIn(("--brand","#aaddff","dark"),[(t.name,t.value,t.theme) for t in self.profile.design_tokens])
 def test_reduced(self):self.assertTrue(self.profile.reduced_motion_detected)
 def test_class(self):self.assertIn("bg-primary",self.profile.utility_classes)
 def test_plan_reuse(self):
  plan=create_plan(self.profile,EnhancementRequest(goal="Enhance dashboard animation"))
  self.assertIn("Reuse existing motion",plan.motion_strategy);self.assertIn("dependency manifest",str(plan.preserve).lower());self.assertIn("design-adaptation-contract",plan.proposed_knowledge)
 def test_target_scope(self):
  plan=create_plan(self.profile,EnhancementRequest(goal="Enhance button",target_paths=["src/App.tsx"]))
  self.assertEqual(plan.candidate_paths,["src/App.tsx"])
 def test_target_unknown(self):
  with self.assertRaises(ValueError):create_plan(self.profile,EnhancementRequest(goal="Enhance button",target_paths=["src/Unknown.tsx"]))
 def test_mutation_not_allowed(self):
  with self.assertRaises(ValueError):create_plan(self.profile,EnhancementRequest(goal="Rewrite all",preserve_functionality=False))
 def test_reject_paths(self):
  for path in ["../x.css","src/../x.css","/tmp/x.css","C:/x.css",".env","server/main.py","src/secrets.ts","src/auth/session.ts","node_modules/a.js","foo/key.js","src/db/data.json","private/skin.css"]:
   with self.subTest(path=path),self.assertRaises(ValidationError):file(path,"fake")
 def test_duplicate(self):
  with self.assertRaises(ValidationError):project(file("src/a.css","x"),file("src/A.css","z"))
 def test_total_budget(self):
  with self.assertRaises(ValidationError):project(*[file(f"src/a{i}.css","a"*32000) for i in range(11)])
 def test_scan_symlinks_secrets_and_truncation(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)/"project";root.mkdir();(root/"index.html").write_text("<h1>Test</h1>")
   (root/".env").write_text("SECRET=not_for_reading")
   (root/"src").mkdir();(root/"src"/"theme.css").write_text(":root{--brand:#123456;}")
   (root/"src"/"secret.ts").write_text("secret")
   other=Path(d)/"other.css";other.write_text(":root{--brand:#abcdef;}")
   try:(root/"linked.css").symlink_to(other)
   except OSError:pass
   snap=scan_local_project(root);paths={x.path for x in snap.files}
   self.assertEqual(paths,{"index.html","src/theme.css"})
 def test_fingerprint(self):
  self.assertEqual(analyze(self.snapshot).fingerprint,self.profile.fingerprint)
  self.assertNotEqual(analyze(project(file("index.html","a"))).fingerprint,analyze(project(file("index.html","b"))).fingerprint)
 def test_brand_drift_warns(self):
  after=analyze(project(file("package.json",'{"dependencies":{"react":"19","vite":"7","tailwindcss":"4","gsap":"3"}}'),file("src/theme.css",":root{--brand:#ff0000;}"),file("src/App.tsx","<button/>")))
  result=compare_profiles(self.profile,after,EnhancementRequest(goal="Polish UI"))
  self.assertEqual(result.status,"review-required");self.assertTrue(result.token_changes);self.assertTrue(result.dependency_changes);self.assertTrue(any("Reduced-motion" in w for w in result.warnings))
 def test_same_scope_no_detected_regressions(self):
  after=analyze(self.snapshot);result=compare_profiles(self.profile,after,EnhancementRequest(goal="Polish UI"))
  self.assertEqual(result.status,"no-detected-structural-regressions")
 def test_retrofit_fixture(self):
  root=ROOT/"examples/retrofit-demo"
  before=analyze(scan_local_project(root/"before"));after=analyze(scan_local_project(root/"after"))
  result=compare_profiles(before,after,EnhancementRequest(goal="Polish existing dashboard"))
  self.assertEqual(result.status,"no-detected-structural-regressions",result.warnings)
  self.assertEqual((root/"before/app.js").read_bytes(),(root/"after/app.js").read_bytes())
  self.assertEqual((root/"before/index.html").read_bytes(),(root/"after/index.html").read_bytes())
 def test_risk_missing_tokens(self):
  p=analyze(project(file("src/view.tsx","<div/>")));q=create_plan(p,EnhancementRequest(goal="Enhance my project"))
  self.assertIn("No reliable tokens",q.design_strategy)
 def test_json_tokens(self):
  p=analyze(project(file("design-tokens.json",'{"color":{"primary":{"$value":"#005599"}},"spacing":{"base":{"$value":"12px"}}}')))
  self.assertTrue(any(t.name=="color.primary" and t.value=="#005599" for t in p.design_tokens))
 def test_profile_path_injection(self):
  d=self.profile.model_dump();d["files_scanned"].append("../secret.css")
  with self.assertRaises(ValidationError):ProjectProfile.model_validate(d)
 def test_theme_config_heuristic(self):
  p=analyze(project(file("tailwind.config.ts","export default { theme: { extend: { colors:{ primary: '#123456' }, fontFamily: 'Inter' } } } }")))
  self.assertTrue(any(t.name=="primary" and t.value=="#123456" for t in p.design_tokens))
class RegressionTests(unittest.TestCase):
 def test_drift_beyond_token_sample(self):
  css=":root{"+"".join(f"--chart-{i}: oklch(0.5 0.1 {i});" for i in range(120))+"--zz: 1 2% 3%;}"
  before=analyze(project(file("src/g.css",css)));after=analyze(project(file("src/g.css",css.replace("1 2% 3%","9 9% 9%"))))
  self.assertNotIn("--zz",[t.name for t in before.design_tokens])
  result=compare_profiles(before,after,EnhancementRequest(goal="Polish UI"))
  self.assertEqual(result.status,"review-required");self.assertEqual(result.token_changes,["--zz (base): observed values changed"])
 def test_dark_theme_scoping(self):
  p=analyze(project(file("src/a.css",".dark{--bg:#000;}\n:root{--brand:#123;}\n@media (prefers-color-scheme: dark){html{color:#fff}:root{--ink:#eee;}}\n.card{--edge:#abc;}")))
  themes={t.name:t.theme for t in p.design_tokens if t.source=="declared-token"}
  self.assertEqual(themes,{"--bg":"dark","--brand":"base","--ink":"dark","--edge":"base"})
 def test_padded_input_stays_fast(self):
  started=time.monotonic()
  analyze(project(file("src/a.css","--a:"+" "*31000+"{"),file("src/b.css",("margin-"*5000)[:32000])))
  self.assertLess(time.monotonic()-started,5)
 def test_deeply_nested_json(self):
  p=analyze(project(file("package.json","["*20000),file("theme.json","["*20000)))
  self.assertIn("Package manifest incomplete or invalid",p.signals)
 @unittest.skipUnless(sys.platform=="win32","Windows junctions")
 def test_scan_skips_junctions(self):
  import _winapi,os
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)/"project";(root/"server").mkdir(parents=True);(root/"server"/"x.ts").write_text("internal");(root/"index.html").write_text("<h1>a</h1>")
   _winapi.CreateJunction(str(root/"server"),str(root/"ui"))
   try:self.assertEqual([f.path for f in scan_local_project(root).files],["index.html"])
   finally:os.rmdir(root/"ui")
 def test_plan_follows_stack_and_components(self):
  p=analyze(project(file("package.json",json.dumps({"dependencies":{"nuxt":"4","vue":"3","@base-ui/react":"1","@radix-ui/react-tabs":"1","motion-v":"1"}})),file("assets/theme.css",":root{"+"".join(f"--color-{i}: #{i:03};" for i in range(40))+"--radius:8px;--space:16px;--motion-duration:180ms;}")))
  plan=create_plan(p,EnhancementRequest(goal="Polish dashboard animation"))
  for expected in ("Vue, Nuxt","@base-ui/react","Radix UI primitives"):self.assertIn(expected,plan.design_strategy)
  self.assertIn("Reuse existing motion-v",plan.motion_strategy)
  self.assertLessEqual({"color","radius","spacing","motion"},{t.role for t in plan.adopt_tokens})
class CssInJsTests(unittest.TestCase):
 def test_templates_objects_and_dynamic_fallback(self):
  p=analyze(project(file("package.json",json.dumps({"dependencies":{"react":"19","styled-components":"6"}})),
   file("src/Button.tsx","import styled from 'styled-components';\nexport const B = styled.button`\n  color: #123456;\n  border-radius: 12px;\n  padding: ${p => p.pad};\n`;"),
   file("src/Card.tsx","export const C=()=> <div style={{ backgroundColor: '#abcdef', borderRadius: 6 }} />")))
  values={(t.role,t.value) for t in p.design_tokens}
  self.assertTrue({("color","#123456"),("radius","12px"),("color","#abcdef"),("radius","6")}<=values,values)
  self.assertIn("CSS-in-JS (observed)",p.styling)
  self.assertTrue(any("src/Button.tsx" in x for x in p.inspection_needed))
  plan=create_plan(p,EnhancementRequest(goal="Polish the button"))
  self.assertTrue(any(x.startswith("Inspect before editing") for x in plan.risk_flags))
 def test_angular_component_styles_and_limited_support(self):
  p=analyze(project(file("package.json",'{"dependencies":{"@angular/core":"20"}}'),file("src/app.component.ts","@Component({ styles: [`h1 { color: #0a0b0c; }`] }) class A {}")))
  self.assertTrue(any(t.value=="#0a0b0c" for t in p.design_tokens));self.assertTrue(any("Angular" in x for x in p.inspection_needed))
 def test_unterminated_templates_stay_fast(self):
  started=time.monotonic()
  analyze(project(file("src/a.ts",("css` styled.a "*3000)[:32000]),file("src/b.tsx",("style={{ color: "*3000)[:32000])))
  self.assertLess(time.monotonic()-started,5)
if __name__=="__main__":unittest.main()
