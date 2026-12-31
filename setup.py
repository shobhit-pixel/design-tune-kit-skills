"""Keep editable repository knowledge at root; bundle only runtime data in wheels."""
from pathlib import Path
import shutil
from setuptools import setup
from setuptools.command.build_py import build_py
RUNTIME_FILES=("references/source-registry.json","references/reference-playbook.json",)
class BuildWithKnowledge(build_py):
    def run(self):
        super().run()
        root=Path(__file__).resolve().parent
        target=Path(self.build_lib)/"creative_intelligence"/"_data"
        for name in ("knowledge","examples"):
            shutil.copytree(root/name,target/name,dirs_exist_ok=True,ignore=shutil.ignore_patterns("__pycache__","*.pyc",".cache","*.png"))
        for name in RUNTIME_FILES:
            if (root/name).is_file():
                (target/name).parent.mkdir(parents=True,exist_ok=True)
                shutil.copy2(root/name,target/name)
setup(cmdclass={"build_py":BuildWithKnowledge})
