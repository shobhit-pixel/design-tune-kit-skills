"""Installed DesignTuneKit audit CLI."""
import argparse,json
from pathlib import Path
from .project import scan_local_project,analyze,create_plan,EnhancementRequest
def main():
    p=argparse.ArgumentParser(description="DesignTuneKit project-aware audit (read only)")
    p.add_argument("project",type=Path)
    p.add_argument("--goal",default="")
    p.add_argument("--mode",choices=["polish","redesign","motion-only","accessibility","performance"],default="polish")
    p.add_argument("--intensity",choices=["subtle","balanced","expressive"],default="balanced")
    p.add_argument("--allow-brand-changes",action="store_true")
    p.add_argument("--allow-new-dependencies",action="store_true")
    p.add_argument("--target",action="append",default=[])
    a=p.parse_args()
    profile=analyze(scan_local_project(a.project))
    result={"profile":profile.model_dump(mode="json")}
    if a.goal:
        plan=create_plan(profile,EnhancementRequest(goal=a.goal,mode=a.mode,intensity=a.intensity,allow_brand_changes=a.allow_brand_changes,allow_new_dependencies=a.allow_new_dependencies,target_paths=a.target))
        result["enhancement_plan"]=plan.model_dump(mode="json")
    print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
