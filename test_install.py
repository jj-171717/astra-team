from pathlib import Path
import subprocess
import sys
import tempfile
import tomllib
import unittest

ROOT=Path(__file__).resolve().parent

class InstallerTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.codex=Path(self.temp.name)/".codex"
        self.skills=Path(self.temp.name)/".agents/skills"
        self.codex.mkdir()
    def tearDown(self):
        self.temp.cleanup()
    def run_install(self,*args):
        return subprocess.run([sys.executable,str(ROOT/"install.py"),"--codex-home",str(self.codex),"--skills-dir",str(self.skills),*args],capture_output=True,text=True)
    def test_dry_run(self):
        self.assertEqual(self.run_install("--dry-run").returncode,0)
        self.assertEqual(list(self.codex.iterdir()),[])
        self.assertFalse(self.skills.exists())
    def test_config_preservation_repeat(self):
        config=self.codex/"config.toml"
        initial='model = "gpt-6.2-sol" # lead\n[agents]\nenabled = true\n[mcp_servers.test]\nurl = "https://example.invalid"\n[profiles.test]\nmodel = "gpt-6-luna"\n'
        config.write_text(initial)
        (self.codex/"AGENTS.md").write_text("Existing guidance\n")
        self.assertEqual(self.run_install().returncode,0)
        actual=tomllib.loads(config.read_text())
        self.assertEqual(actual,dict(tomllib.loads(initial),model="gpt-6.3-astra"))
        self.assertIn("# lead",config.read_text())
        self.assertIn("already installed",self.run_install().stdout)
        self.assertTrue((self.codex/"AGENTS.md").read_text().startswith("Existing guidance\n"))
        self.assertTrue((self.skills/"astra-team/SKILL.md").exists())
        self.assertEqual(len(list((self.codex/"agents").glob("*.toml"))),3)
        backup=next((self.codex/"astra-team-backups").iterdir())
        self.assertEqual((backup/"codex/config.toml").read_text(),initial)
    def test_override(self):
        override=self.codex/"AGENTS.override.md"
        override.write_text("Override guidance\n")
        self.assertEqual(self.run_install().returncode,0)
        self.assertIn("Astra Team",override.read_text())
        self.assertTrue(override.read_text().startswith("Override guidance\n"))
        self.assertIn("Astra Team",(self.codex/"AGENTS.md").read_text())
    def test_keep_model(self):
        config=self.codex/"config.toml"
        config.write_text('model = "gpt-6-luna"\n')
        self.assertEqual(self.run_install("--keep-model").returncode,0)
        self.assertEqual(tomllib.loads(config.read_text())["model"],"gpt-6-luna")
    def test_conflict(self):
        self.skills.mkdir(parents=True)
        d=self.skills/"astra-team"
        d.mkdir()
        (d/"SKILL.md").write_text("different")
        self.assertNotEqual(self.run_install().returncode,0)
        self.assertFalse((self.codex/"AGENTS.md").exists())
    def test_bad_config(self):
        (self.codex/"config.toml").write_text("invalid toml")
        self.assertNotEqual(self.run_install().returncode,0)
        self.assertFalse(self.skills.exists())
    def test_role_models(self):
        expected={"luna":("gpt-6-luna","high"),"sol":("gpt-6.2-sol","medium"),"review":("gpt-6.2-sol","high")}
        for role,(model,effort) in expected.items():
            obj=tomllib.loads((ROOT/f"astra-team-{role}.toml").read_text())
            self.assertEqual(obj["name"],f"astra-team-{role}")
            self.assertEqual((obj["model"],obj["model_reasoning_effort"]),(model,effort))
            self.assertTrue(obj["developer_instructions"])
if __name__ == "__main__":
    unittest.main()
