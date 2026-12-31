"""Run locally on an authorized existing video: python probe_export.py path-to-video."""
import argparse,json,subprocess
from pathlib import Path
def inspect(path):
    file=Path(path).resolve(strict=True)
    if not file.is_file(): raise ValueError("Choose a local media file")
    proc=subprocess.run(["ffprobe","-v","error","-show_format","-show_streams","-of","json",str(file)],check=True,capture_output=True,text=True,timeout=30)
    return json.loads(proc.stdout)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("path")
    print(json.dumps(inspect(p.parse_args().path),indent=2))
