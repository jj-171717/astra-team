import io
import json
import os
from pathlib import Path
import runpy
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

EVALS = Path(__file__).resolve().parent / "evals"
RUNNER = runpy.run_path(str(EVALS / "run.py"))


def replace(workdir, name, old, new):
    path = workdir / name
    text = path.read_text(encoding="utf-8")
    assert old in text, f"{name} no longer contains {old!r}"
    path.write_text(text.replace(old, new), encoding="utf-8")


def solve_bug(workdir):
    replace(workdir, "invoicing/pricing.py", "rules = STANDARD_RULES\n    rules += customer.rules\n    return rules",
            "return [*STANDARD_RULES, *customer.rules]")


def solve_feature(workdir):
    replace(workdir, "expenses/core.py", "def grand_total(", '''def totals_by_month(expenses):
    totals = defaultdict(Decimal)
    for expense in expenses:
        totals[expense.day.strftime("%Y-%m")] += expense.amount
    return sorted(totals.items())


def grand_total(''')
    replace(workdir, "expenses/output.py", "def format_text(", '''import json


def format_json(group_by, totals, grand_total):
    groups = [{"key": key, "total": f"{amount:.2f}"} for key, amount in totals]
    return json.dumps({"group_by": group_by, "groups": groups, "grand_total": f"{grand_total:.2f}"})


def format_text(''')
    replace(workdir, "expenses/cli.py", "totals_by_category\nfrom .output import format_text",
            "totals_by_category, totals_by_month\nfrom .output import format_json, format_text")
    replace(workdir, "expenses/cli.py", "    return parser\n", '''    parser.add_argument("--group-by", choices=["category", "month"], default="category")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    return parser
''')
    replace(workdir, "expenses/cli.py", "    print(format_text(totals_by_category(expenses), grand_total(expenses)))",
            '''    totals = (totals_by_month if args.group_by == "month" else totals_by_category)(expenses)
    if args.format == "json":
        print(format_json(args.group_by, totals, grand_total(expenses)))
    else:
        print(format_text(totals, grand_total(expenses)))''')
    replace(workdir, "README.md", "largest first.", "largest first. Use `--group-by month` and `--format json`.")
    (workdir / "tests/test_options.py").write_text('''import unittest
from expenses.output import format_json


class OptionTests(unittest.TestCase):
    def test_json_month(self):
        self.assertIn("month", format_json("month", [], 0))
''', encoding="utf-8")


def solve_search(workdir):
    with tempfile.TemporaryDirectory() as temp:
        answers = runpy.run_path(str(EVALS / "tasks/search/generate.py"))["generate"](temp)
    (workdir / "answer.json").write_text(json.dumps(answers), encoding="utf-8")


SOLUTIONS = {"bug": solve_bug, "feature": solve_feature, "search": solve_search}

# Stands in for the codex program. FAKE_MODE chooses what it does.
FAKE_CODEX = '''import json, os, sys, time
mode = os.environ["FAKE_MODE"]
with open(os.environ["FAKE_LOG"], "a") as log:
    log.write(json.dumps(sys.argv[1:]) + "\\n")
def emit(**event):
    print(json.dumps(event), flush=True)
root = "root-" + str(os.getpid())
emit(type="thread.started", thread_id=root)
errors = {"error": "Tool crashed", "sign-in": "unexpected status 401 Unauthorized",
          "limit": "You\\u2019ve hit your usage limit.",
          "rate": "exceeded retry limit, last status: 429 Too Many Requests"}
if mode in errors:
    emit(type="turn.failed", error={"message": errors[mode]})
    sys.exit(1)
if mode == "non-json":
    print("something broke")
    print("boom", file=sys.stderr)
    sys.exit(1)
team = "--subagents" in sys.argv and mode != "no-helpers"
if team:
    emit(type="item.completed", item={"type": "collab_tool_call", "tool": "spawn_agent", "receiver_thread_ids": ["h1"]})
    emit(type="item.completed", item={"type": "collab_tool_call", "tool": "wait", "receiver_thread_ids": ["other"]})
    folder = os.path.join(os.environ["CODEX_HOME"], "sessions", "2026")
    os.makedirs(folder, exist_ok=True)
    # h2 is a helper of a helper: only its session file shows it.
    for thread, total in ((root, 999), ("h1", 100), ("h2", 7)):
        if mode == "no-session-files":
            break
        with open(os.path.join(folder, "rollout-" + root + thread + ".jsonl"), "w") as file:
            meta = {"type": "session_meta", "payload": {"id": thread, "session_id": root}}
            file.write(json.dumps(meta) + "\\n")
            for count in (1, total):
                usage = {"input_tokens": count, "cached_input_tokens": 1, "output_tokens": 0}
                payload = {"type": "token_count", "info": {"total_token_usage": usage}}
                file.write(json.dumps({"type": "event_msg", "payload": payload}) + "\\n")
if mode == "timeout":
    time.sleep(30)
emit(type="error", message="Reconnecting... 1/5")
emit(type="turn.completed", usage={"input_tokens": 1000, "cached_input_tokens": 900, "output_tokens": 15})
'''


class CheckTests(unittest.TestCase):
    def test_checks_fail_untouched_and_pass_solved(self):
        for task, solve in SOLUTIONS.items():
            with self.subTest(task=task), tempfile.TemporaryDirectory() as temp:
                workdir = Path(temp)
                RUNNER["prepare"](task, workdir)
                passed, detail = RUNNER["grade"](task, workdir)
                self.assertFalse(passed, detail)
                solve(workdir)
                passed, detail = RUNNER["grade"](task, workdir)
                self.assertTrue(passed, detail)

    def test_fixture_tests_pass_untouched(self):
        for task in ("bug", "feature"):
            with self.subTest(task=task), tempfile.TemporaryDirectory() as temp:
                RUNNER["prepare"](task, temp)
                result = RUNNER["subprocess"].run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests"],
                                                  cwd=temp, capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertNotIn("Ran 0 tests", result.stderr)

    def test_search_fixture_is_deterministic(self):
        def snapshot():
            with tempfile.TemporaryDirectory() as temp:
                RUNNER["prepare"]("search", temp)
                return {p.relative_to(temp).as_posix(): p.read_bytes() for p in Path(temp).rglob("*") if p.is_file()}
        first = snapshot()
        self.assertEqual(first, snapshot())
        self.assertGreaterEqual(len(first), 300)


@unittest.skipIf(os.name == "nt", "the fake codex is a POSIX script")
class RunnerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        fake = self.root / "bin/codex"
        fake.parent.mkdir()
        fake.write_text(f"#!{sys.executable}\n{FAKE_CODEX}", encoding="utf-8")
        fake.chmod(0o755)
        for folder, source, name in RUNNER["MANAGED"]:
            target = self.installed(folder, name)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes((EVALS.parent / source).read_bytes())
        self.log = self.root / "calls.log"
        self.out = self.root / "out.json"

    def tearDown(self):
        self.temp.cleanup()

    def installed(self, folder, name):
        return self.root / ("codex-home" if folder == "codex" else "user/.agents/skills") / name

    def run_evals(self, *args, mode="success"):
        env = {"PATH": f"{self.root / 'bin'}{os.pathsep}{os.environ['PATH']}", "FAKE_MODE": mode,
               "FAKE_LOG": str(self.log), "HOME": str(self.root / "user"),
               "CODEX_HOME": str(self.root / "codex-home")}
        output = io.StringIO()
        with patch.dict(os.environ, env), redirect_stdout(output):
            code = RUNNER["main"]([*args, "--out", str(self.out)])
        return code, output.getvalue()

    def records(self):
        return json.loads(self.out.read_text())["runs"]

    def test_needs_yes_and_dry_run_calls_nothing(self):
        code, output = self.run_evals()
        self.assertEqual(code, 2)
        self.assertEqual(self.run_evals("--dry-run")[0], 0)
        self.assertIn("6 runs on your own Codex usage", output)
        self.assertIn("no spending cap", output)
        self.assertNotRegex(output, r"\$\d|USD")
        self.assertFalse(self.log.exists())
        self.assertFalse(self.out.exists())

    def test_success(self):
        code, output = self.run_evals("--yes", "--tasks", "bug", "--runs", "2")
        self.assertEqual(code, 0)
        records = self.records()
        self.assertEqual([(r["arm"], r["run"]) for r in records], [("team", 1), ("solo", 1), ("solo", 2), ("team", 2)])
        team_record, solo_record = records[0], records[1]
        keys = ("main_tokens", "helper_tokens", "tokens", "helpers", "error", "note")
        self.assertEqual([team_record[k] for k in keys], [1015, 107, 1122, 2, None, None])
        self.assertEqual([solo_record[k] for k in keys], [1015, 0, 1015, 0, None, None])
        self.assertFalse(team_record["passed"])
        self.assertIn("| 2,030 | 214 | 2,244 | 4 |", output)
        self.assertIn("/hooks", output)
        self.assertNotRegex(output, r"\$\d|USD")
        calls = [json.loads(line) for line in self.log.read_text().splitlines()]
        team, solo = calls[0], calls[1]
        self.assertEqual(team[-1].split("\n", 1)[1], solo[-1].split("\n", 1)[1])
        self.assertTrue(team[-1].startswith("Use the $astra-team skill for this task."))
        self.assertTrue(solo[-1].startswith("Do this task yourself, without helpers or skills."))
        self.assertIn("--subagents", team)
        self.assertIn("--no-subagents", solo)
        for call in (team, solo):
            self.assertEqual(call[:2], ["exec", "--json"])
            for flag, value in (("-m", "gpt-6.3-astra"), ("--effort", "medium"), ("-s", "workspace-write")):
                self.assertEqual(call[call.index(flag) + 1], value)
            self.assertIn("--skip-git-repo-check", call)
            self.assertNotIn("--ephemeral", call)
            self.assertFalse(any("bypass" in arg or "dangerously" in arg for arg in call))

    def test_unreadable_session_files_leave_totals_unavailable(self):
        _, output = self.run_evals("--yes", "--tasks", "bug", "--arms", "team", mode="no-session-files")
        record = self.records()[0]
        self.assertEqual((record["main_tokens"], record["helper_tokens"], record["tokens"], record["helpers"]),
                         (1015, None, None, 1))
        self.assertIn("| 1,015 | n/a | n/a | 1 |", output)

    def test_team_not_used_is_flagged(self):
        _, output = self.run_evals("--yes", "--tasks", "bug", "--arms", "team", mode="no-helpers")
        self.assertIn("team not used", output)

    def test_failures_show_missing_values_as_unavailable(self):
        for mode, args, expected, note in (("error", (), "Tool crashed", "team use unknown"),
                                           ("non-json", (), "boom", "team use unknown"),
                                           ("timeout", ("--timeout", "2"), "timeout after", None)):
            with self.subTest(mode=mode):
                code, output = self.run_evals("--yes", "--tasks", "bug", "--arms", "team", *args, mode=mode)
                self.assertEqual(code, 0)
                self.assertIn(expected, output)
                self.assertIn("| team | 0/0, 1 error |", output)
                record = self.records()[0]
                self.assertIn(expected, record["error"])
                self.assertIsNone(record["tokens"])
                self.assertEqual(record["note"], note)

    def test_preflight_refuses_a_missing_or_different_install(self):
        for folder, source, name in RUNNER["MANAGED"]:
            for content in (None, "old"):
                with self.subTest(name=source, content=content):
                    path = self.installed(folder, name)
                    original = path.read_bytes()
                    path.unlink() if content is None else path.write_text(content)
                    with self.assertRaises(SystemExit) as stopped:
                        self.run_evals("--yes", "--tasks", "bug")
                    self.assertIn(source, str(stopped.exception))
                    self.assertIn("install.py", str(stopped.exception))
                    self.assertFalse(self.log.exists())
                    path.write_bytes(original)

    def test_preflight_matches_what_the_installer_writes(self):
        home, skills = self.root / "fresh", self.root / "fresh-skills"
        result = RUNNER["subprocess"].run([sys.executable, str(EVALS.parent / "install.py"), "--codex-home", str(home),
                                           "--skills-dir", str(skills)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len(RUNNER["check_installed"](home, skills)), len(RUNNER['MANAGED']))

    def test_preflight_on_windows_does_not_expect_the_hook(self):
        self.installed("codex", "hooks/astra-team-readonly.py").unlink()
        check = RUNNER["check_installed"]
        with patch.dict(check.__globals__, {"is_windows": lambda: True}):
            self.assertEqual(len(check(self.root / "codex-home", self.root / "user/.agents/skills")), len(RUNNER['MANAGED'])-1)

    def test_output_that_is_not_utf8_does_not_stop_the_run(self):
        script = r"""import sys
sys.stdout.buffer.write(b'\xff\n{"type": "turn.completed", "usage": {}}\n')
sys.stderr.buffer.write(b'\xfe')"""
        events, error = RUNNER["run_codex"]([sys.executable, "-c", script], self.root, 60)
        self.assertEqual((events["usage"], error), ({}, None))

    def test_results_keep_installed_hashes_and_solo_needs_none(self):
        self.run_evals("--yes", "--tasks", "bug")
        installed = json.loads(self.out.read_text())["settings"]["installed"]
        self.assertEqual(len(installed),len(RUNNER['MANAGED']))
        self.assertIn('research.py',installed)
        self.assertIn('loop.py',installed)
        self.assertIn('board.py',installed)
        for name, value in installed.items():
            self.assertEqual(value, RUNNER["hashlib"].sha256((EVALS.parent / name).read_bytes()).hexdigest())
        self.installed("codex", "hooks/astra-team-readonly.py").unlink()
        self.assertEqual(self.run_evals("--yes", "--tasks", "bug", "--arms", "solo")[0], 0)

    def test_stops_early_only_on_sign_in_and_limit_errors(self):
        for mode, code, count in (("sign-in", 1, 1), ("limit", 1, 1), ("rate", 1, 1), ("error", 0, 2)):
            with self.subTest(mode=mode):
                result, output = self.run_evals("--yes", "--tasks", "bug", mode=mode)
                self.assertEqual(result, code)
                self.assertEqual(len(self.records()), count)
                self.assertEqual("Stopped early" in output, bool(code))

    def test_errors_are_not_failed_tasks(self):
        base = {"task": "bug", "arm": "team", "wall_seconds": 60, "main_tokens": None, "helper_tokens": None,
                "tokens": None, "helpers": None, "note": None, "check": "no"}
        rows = [dict(base, run=n, passed=passed, error=error) for n, (passed, error) in
                enumerate(((True, None), (False, None), (False, "timeout"), (True, "error")), 1)]
        self.assertIn("| team | 1/2, 2 errors |", RUNNER["summary"](rows))

    def test_first_arm_alternates_across_tasks_and_runs(self):
        for runs, firsts in ((1, ["team", "solo", "team"]),
                             (2, ["team", "solo", "solo", "team", "team", "solo"])):
            with self.subTest(runs=runs):
                planned = RUNNER["plan"](["bug", "feature", "search"], ["team", "solo"], runs)
                self.assertEqual([arm for _, arm, _ in planned[::2]], firsts)

    def test_missing_token_counts_are_unavailable(self):
        for usage, expected in ((None, None), ({}, None), ({"input_tokens": 1}, None),
                                ({"input_tokens": 3, "cached_input_tokens": 2, "output_tokens": 1}, 4)):
            with self.subTest(usage=usage):
                self.assertEqual(RUNNER["token_count"](usage), expected)


if __name__ == "__main__":
    unittest.main()
