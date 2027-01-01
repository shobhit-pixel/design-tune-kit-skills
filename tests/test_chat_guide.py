"""The chat-only guide must contain every published skill and reference."""
import runpy
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILDER = runpy.run_path(str(ROOT / "site" / "build.py"))


class ChatGuideTests(unittest.TestCase):
    def test_chat_guide_has_all_public_markdown(self):
        guide = BUILDER["build_chat_guide"](ROOT)
        primary = sorted((ROOT / "skills").glob("*/SKILL.md"))
        references = sorted((ROOT / "skills").glob("*/references/**/*.md"))
        self.assertGreater(len(primary), 0)
        for path in primary + references:
            name = path.relative_to(ROOT).as_posix()
            with self.subTest(path=name):
                self.assertIn(name, guide)
                self.assertIn(path.read_text(encoding="utf-8").rstrip(), guide)
        self.assertIn((ROOT / "LICENSE").read_text(encoding="utf-8").rstrip(), guide)
        self.assertIn("not a permanent installation", guide)

    def test_site_build_exposes_download_and_copy_prompt(self):
        with tempfile.TemporaryDirectory() as temp:
            out = Path(temp) / "site"
            BUILDER["build"](ROOT, out)
            self.assertEqual((out / "chat-guide.md").read_text(encoding="utf-8"),
                             BUILDER["build_chat_guide"](ROOT))
            start = (out / "start.html").read_text(encoding="utf-8")
            home = (out / "index.html").read_text(encoding="utf-8")
            self.assertIn('href="chat-guide.md" download', start)
            self.assertIn("Copy chat prompt", start)
            self.assertIn('href="start.html#chat"', home)


if __name__ == "__main__":
    unittest.main()
