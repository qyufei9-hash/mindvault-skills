"""Behavioral tests on synthetic directories; no actual user files."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "find_folders.py"

class RouterTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="router-fixtures-")
        self.root = Path(self.tmp.name)
        for p in ("学习/高数", "学习/英语", "财务/发票", "3D/Blender/动画",
                  "3D/Blender/模型", "3D/Rhino/动画", "GitHub/MindVault", "设计/作品集", "Downloads"):
            (self.root / p).mkdir(parents=True)
    def tearDown(self):
        self.tmp.cleanup()
    def run_router(self, filename, intent, keyword=None):
        cmd = [sys.executable, str(SCRIPT), "--root", str(self.root), "--file", filename, "--intent", intent]
        if keyword:
            cmd += ["--keyword", keyword]
        out = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", check=True)
        result = json.loads(out.stdout)
        self.assertTrue(result["read_only"])
        self.assertTrue(result["requires_user_confirmation"])
        return result
    def test_same_extension_different_intents(self):
        a = self.run_router("final.pdf", "高数期末复习", "高数")
        b = self.run_router("final.pdf", "财务发票", "发票")
        self.assertEqual(Path(a["candidates"][0]["directory"]), self.root / "学习/高数")
        self.assertEqual(Path(b["candidates"][0]["directory"]), self.root / "财务/发票")
    def test_project_specific_code(self):
        a = self.run_router("main.py", "MindVault代码开发", "MindVault")
        self.assertEqual(Path(a["candidates"][0]["directory"]), self.root / "GitHub/MindVault")
    def test_creation_purpose_over_model_extension(self):
        a = self.run_router("project.blend", "短片动画工程", "Blender")
        self.assertEqual(Path(a["candidates"][0]["directory"]), self.root / "3D/Blender/动画")
    def test_portfolio(self):
        a = self.run_router("portfolio.pdf", "设计作品集", "作品集")
        self.assertEqual(Path(a["candidates"][0]["directory"]), self.root / "设计/作品集")
    def test_unknown_intent(self):
        self.assertEqual(self.run_router("misc.bin", "不明用途")["candidates"], [])
    def test_filename_path_rejected(self):
        out = subprocess.run([sys.executable, str(SCRIPT), "--root", str(self.root), "--file",
                              "../bad.txt", "--intent", "学习"], capture_output=True)
        self.assertNotEqual(out.returncode, 0)
    def test_collision_report_only(self):
        target = self.root / "学习/高数/final.pdf"
        target.write_bytes(b"synthetic fixture")
        a = self.run_router("final.pdf", "高数期末复习", "高数")
        match = next(x for x in a["candidates"] if Path(x["destination"]) == target)
        self.assertTrue(match["destination_exists"])
        self.assertEqual(target.read_bytes(), b"synthetic fixture")

if __name__ == "__main__":
    unittest.main()
