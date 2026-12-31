"""Copy skills to one explicit local client scope without overwriting existing skills."""
import argparse,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser()
p.add_argument("client",choices=["claude","codex"])
p.add_argument("--project",type=Path,help="Install at this project root; omit for personal/local skills.")
p.add_argument("--only",help="Install one skill, e.g. master-creative-production; default all.")
p.add_argument("--apply",action="store_true",help="Without this flag only prints the installation plan.")
a=p.parse_args()
base=(a.project.resolve(strict=True) if a.project else Path.home())/(".claude" if a.client=="claude" else ".agents")/"skills"
sources=[d for d in sorted((ROOT/"skills").iterdir()) if d.is_dir() and (d/"SKILL.md").is_file() and (not a.only or d.name==a.only)]
if not sources:p.error("No matching skill")
for d in sources:
 dest=base/d.name
 if dest.exists(): print("SKIP existing",dest);continue
 print("INSTALL" if a.apply else "PLAN",dest)
 if a.apply:shutil.copytree(d,dest)
