"""Generate each skill's bundled references/ so skills work without the MCP server.
Run after editing knowledge entries or a skill's related IDs. --check fails on drift.
"""
import argparse,json,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SHARED=ROOT/"docs"/"skill-shared"

def render(entry:dict)->str:
    lines=[f"# {entry['title']}","",entry["description"],"",entry["explanation"],""]
    for key,title in (("use_cases","Use for"),("avoid_when","Avoid when"),("steps","Steps"),("performance","Performance"),("accessibility","Accessibility")):
        lines+=[f"## {title}",""]+[f"- {x}" for x in entry[key]]+[""]
    if entry.get("animation"):
        lines+=["## Motion specification",""]+[f"- {k.replace('_',' ')}: {', '.join(v) if isinstance(v,list) else v}" for k,v in entry["animation"].items()]+[""]
    if entry.get("prompt_template"):lines+=["## Prompt template","","```text",entry["prompt_template"],"```",""]
    lines+=["## Browser support","",entry["browser_support"],""]
    return "\n".join(lines)

def expected()->dict:
    entries={e["id"]:e for e in (json.loads(p.read_text(encoding="utf-8")) for p in (ROOT/"knowledge").rglob("*.json"))}
    shared={f.name:f.read_text(encoding="utf-8").replace("\r\n","\n") for f in sorted(SHARED.glob("*.md"))}
    files={}
    for skill in sorted((ROOT/"skills").glob("*/SKILL.md")):
        refs=skill.parent/"references"
        for name,text in shared.items():files[refs/name]=text
        for i in re.findall(r"^- `([a-z0-9-]+)`\r?$",skill.read_text(encoding="utf-8"),re.M):
            files[refs/f"{i}.md"]=render(entries[i])
    return files

def main():
    p=argparse.ArgumentParser();p.add_argument("--check",action="store_true");a=p.parse_args()
    files=expected()
    present=set((ROOT/"skills").glob("*/references/*.md"))
    drift=[f for f,text in files.items() if not f.is_file() or f.read_text(encoding="utf-8").replace("\r\n","\n")!=text]+sorted(present-set(files))
    if a.check:
        if drift:sys.exit("Skill references out of date: "+", ".join(str(f.relative_to(ROOT)) for f in drift[:8]))
        print(f"{len(files)} skill reference files are current");return
    for f in present-set(files):f.unlink()
    for f,text in files.items():
        f.parent.mkdir(exist_ok=True);f.write_text(text,encoding="utf-8",newline="\n")
    print(f"Wrote {len(files)} skill reference files")
if __name__=="__main__":main()
