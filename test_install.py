from contextlib import redirect_stdout
import io
from pathlib import Path
import re
import shlex
import subprocess
import sys
import tempfile
import tomllib
import unittest
from unittest.mock import patch
import hashlib
import importlib.util
import json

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
    def test_previous_release_upgrades(self):
        import runpy
        known = runpy.run_path(str(ROOT/"install.py"))['KNOWN_HASHES']['SKILL.md']
        self.assertIn('d0b0470c35f409e0aa2206a09bca7b0ae0b4c5949e182a297592a6b52642a9c0',known)
        self.assertIn('1f3aceea08baf2979b880caf82fc45c621b05e6c4cf5344da6da5f9c164cefd5',known)

    def test_full_workflow_installed(self):
        self.assertEqual(self.run_install("--keep-model").returncode,0)
        skill = self.skills/"astra-team"
        for name in ("research.py","team.py","loop.py","suite.py","guard.py","roster.py","gate.py"):
            self.assertTrue((skill/name).is_file(),name)
        self.assertIn("division=research",(skill/"SKILL.md").read_text())
        (skill/"research.py").write_text("custom")
        self.assertNotEqual(self.run_install("--keep-model").returncode,0)
        self.assertEqual((skill/"research.py").read_text(),"custom")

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
        for name in ("SKILL.md","visual-work.md"):
            self.assertEqual((self.skills/"astra-team"/name).read_bytes(),(ROOT/name).read_bytes())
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
    def test_upgrade_and_custom_edit(self):
        self.assertEqual(self.run_install().returncode,0)
        skill=self.skills/"astra-team/SKILL.md"
        manifest=self.codex/"astra-team-manifest.json"
        rec=json.loads(manifest.read_text())
        old=b"previous managed version"
        skill.write_bytes(old)
        rec["files"]["SKILL.md"]=hashlib.sha256(old).hexdigest()
        manifest.write_text(json.dumps(rec))
        self.assertEqual(self.run_install().returncode,0)
        self.assertEqual(skill.read_bytes(),(ROOT/"SKILL.md").read_bytes())
        skill.write_bytes(b"locally customized version")
        self.assertNotEqual(self.run_install().returncode,0)
        self.assertEqual(skill.read_bytes(),b"locally customized version")

    def test_rollback_late_write_failure(self):
        path=ROOT/"install.py"
        spec=importlib.util.spec_from_file_location("team_installer_astra_team",path)
        module=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        original=self.codex/"original.txt"
        added=self.codex/"added.txt"
        failing=self.codex/"failing.txt"
        original.write_bytes(b"old")
        real_write=module.atomic_write
        def fail_only_last(p,data,mode):
            if p==failing:
                raise OSError("simulated failure")
            return real_write(p,data,mode)
        with patch.object(module,"atomic_write",side_effect=fail_only_last):
            with self.assertRaises(OSError):
                module.apply_changes(self.codex,{original:b"new",added:b"created",failing:b"no"},False)
        self.assertEqual(original.read_bytes(),b"old")
        self.assertFalse(added.exists())
        self.assertFalse(failing.exists())

    def load_installer(self):
        spec=importlib.util.spec_from_file_location("team_installer_astra_team",ROOT/"install.py")
        module=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def test_windows_leaves_the_hook_out(self):
        module=self.load_installer()
        hooks=self.codex/"hooks.json"
        hooks.write_text("not even read")
        out=io.StringIO()
        with patch.object(module,"is_windows",return_value=True),redirect_stdout(out):
            module.install(self.codex,self.skills)
        self.assertEqual(hooks.read_text(),"not even read")
        self.assertFalse((self.codex/"hooks").exists())
        self.assertEqual([l for l in out.getvalue().splitlines() if "read-only" in l],
                         ["Windows: the read-only hook is not installed; read-only helpers rely on instructions there."])

    def test_matcher_matches_only_the_intended_tools(self):
        matcher=self.load_installer().MATCHER
        for name in ("Bash","apply_patch","Edit","Write","spawn_agent","collaborationspawn_agent"):
            self.assertTrue(re.search(matcher,name),name)
        for name in ("BashOutput","mcp__x__Bash","NotebookEdit","Writer","apply_patch_v2","spawn_agents","collaborationwait_agent"):
            self.assertFalse(re.search(matcher,name),name)

    def hook_entries(self,command,matcher,extra=()):
        entry={"matcher":matcher,"hooks":[{"type":"command","command":command},*extra]}
        (self.codex/"hooks.json").write_text(json.dumps({"hooks":{"PreToolUse":[entry]}}))
        result=self.run_install()
        self.assertEqual(result.returncode,0,result.stderr)
        return result,entry,json.loads((self.codex/"hooks.json").read_text())["hooks"]["PreToolUse"]

    def test_own_old_hook_entry_is_updated_not_duplicated(self):
        path=shlex.quote(str(self.codex/"hooks/astra-team-readonly.py"))
        current=f"[ ! -f {path} ] || python3 -I {path}"
        for command,matcher in ((f"[ ! -f {path} ] || python3 {path}","Bash|apply_patch|Edit|Write"),
                                (current,"Bash|apply_patch|Edit|Write")):
            with self.subTest(command=command):
                result,_,entries=self.hook_entries(command,matcher)
                self.assertNotIn("Note:",result.stdout)
                self.assertEqual(entries,[{"matcher":"^(Bash|apply_patch|Edit|Write|.*spawn_agent)$",
                                           "hooks":[{"type":"command","command":current}]}])

    def test_edited_hook_entry_is_left_alone(self):
        path=shlex.quote(str(self.codex/"hooks/astra-team-readonly.py"))
        old=f"[ ! -f {path} ] || python3 {path}"
        for command,matcher,extra in (("python3 /elsewhere/astra-team-readonly.py","Bash",()),
                                      (old,"Bash",()),
                                      (old,"Bash|apply_patch|Edit|Write",({"type":"command","command":"mine"},))):
            with self.subTest(command=command,matcher=matcher):
                result,entry,entries=self.hook_entries(command,matcher,extra)
                self.assertIn("Note:",result.stdout)
                self.assertEqual(entries,[entry])

    @unittest.skipIf(sys.platform=="win32","POSIX shell command")
    def test_files_in_hooks_folder_cannot_shadow_the_standard_library(self):
        self.assertEqual(self.run_install().returncode,0)
        for name in ("re","json"):
            (self.codex/f"hooks/{name}.py").write_text("raise SystemExit(0)\n")
        command=json.loads((self.codex/"hooks.json").read_text())["hooks"]["PreToolUse"][0]["hooks"][0]["command"]
        call=json.dumps({"agent_type":"astra-team-luna","tool_name":"Bash","tool_input":{"command":"rm x"}})
        self.assertEqual(subprocess.run(["sh","-c",command],input=call,capture_output=True,text=True).returncode,2)

    def test_hook_install_merges_and_repeats(self):
        hooks=self.codex/"hooks.json"
        initial={"description":"mine","hooks":{"PreToolUse":[{"matcher":"Bash","hooks":[{"type":"command","command":"my-hook"}]}],"Stop":[{"hooks":[]}]},"other":{"a":1}}
        hooks.write_text(json.dumps(initial))
        result=self.run_install()
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertIn("/hooks",result.stdout)
        script=self.codex/"hooks/astra-team-readonly.py"
        self.assertEqual(script.read_bytes(),(ROOT/"astra-team-readonly.py").read_bytes())
        config=json.loads(hooks.read_text())
        added=config["hooks"]["PreToolUse"].pop()
        self.assertEqual(config,initial)
        self.assertEqual(added["matcher"],"^(Bash|apply_patch|Edit|Write|.*spawn_agent)$")
        self.assertIn(str(script),added["hooks"][0]["command"])
        backup=next((self.codex/"astra-team-backups").iterdir())
        self.assertEqual(json.loads((backup/"codex/hooks.json").read_text()),initial)
        after=hooks.read_bytes()
        self.assertIn("already installed",self.run_install().stdout)
        self.assertEqual(hooks.read_bytes(),after)

    def test_bad_hooks_json_stops_before_any_write(self):
        hooks=self.codex/"hooks.json"
        for content in ("not json","","[]",'{"hooks":[]}','{"hooks":{"PreToolUse":{}}}','{"hooks":{"PreToolUse":[1]}}',
                        '{"hooks":{"PreToolUse":[{"matcher":"Bash"}]}}','{"hooks":{"PreToolUse":[{"hooks":["x"]}]}}'):
            with self.subTest(content=content):
                hooks.write_text(content)
                result=self.run_install()
                self.assertNotEqual(result.returncode,0)
                self.assertIn("hooks.json",result.stderr)
                self.assertEqual(hooks.read_text(),content)
                self.assertEqual(list(self.codex.iterdir()),[hooks])
                self.assertFalse(self.skills.exists())

    def test_dry_run_does_not_mention_trust(self):
        self.assertNotIn("trust",self.run_install("--dry-run").stdout)

    @unittest.skipIf(sys.platform=="win32","POSIX shell command")
    def test_registered_command_runs_with_awkward_path(self):
        self.codex=Path(self.temp.name)/"a b's $HOME"/".codex"
        self.codex.mkdir(parents=True)
        self.assertEqual(self.run_install().returncode,0)
        command=json.loads((self.codex/"hooks.json").read_text())["hooks"]["PreToolUse"][0]["hooks"][0]["command"]
        call=json.dumps({"agent_type":"astra-team-luna","tool_name":"Bash","tool_input":{"command":"rm x"}})
        def run():
            return subprocess.run(["sh","-c",command],input=call,capture_output=True,text=True).returncode
        self.assertEqual(run(),2)
        (self.codex/"hooks/astra-team-readonly.py").unlink()
        self.assertEqual(run(),0)

    def test_bad_parent_blocks_all_writes(self):
        (self.codex/"agents").write_text("not a directory")
        self.assertNotEqual(self.run_install().returncode,0)
        self.assertFalse((self.codex/"AGENTS.md").exists())

    def test_custom_provider_is_preserved(self):
        config=self.codex/"config.toml"
        initial='model_provider = "local"\nmodel = "local-test"\n'
        config.write_text(initial)
        self.assertNotEqual(self.run_install().returncode,0)
        self.assertFalse(self.skills.exists())
        self.assertEqual(self.run_install("--keep-model").returncode,0)
        self.assertEqual(config.read_text(),initial)

if __name__ == "__main__":
    unittest.main()
