#!/usr/bin/env python3
"""Run the same tasks with the Astra Team and solo in Codex, and grade both with hidden checks."""
import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import runpy
import shutil
import signal
import subprocess
import sys
import tempfile
import time

EVALS = Path(__file__).resolve().parent
REPO = EVALS.parent
MODEL = "gpt-6.3-astra"
# What install.py copies, apart from what it merges: (file here, folder it goes to, path in it).
RUNTIME = runpy.run_path(str(REPO/'roster.py'))['RUNTIME']
SUPPORT = ('SKILL.md','visual-work.md','COORDINATION.md','RESEARCH.md',*RUNTIME)
MANAGED = (*(("skills", name, f"astra-team/{name}") for name in SUPPORT),
           *(("codex", f"astra-team-{role}.toml", f"agents/astra-team-{role}.toml") for role in ("luna", "sol", "review")),
           ("codex", "astra-team-readonly.py", "hooks/astra-team-readonly.py"))
# Errors that every later run would hit too.
FATAL = re.compile(r"authenticat|unauthorized|not logged in|(sign|log) ?in again|api key|refresh token|"
                   r"usage limit|rate.?limit|too many requests|quota|status:? (401|429)", re.IGNORECASE)
TASKS = ("bug", "feature", "search")
ARMS = ("team", "solo")
PREFIX = {
    "team": "Use the $astra-team skill for this task.",
    "solo": "Do this task yourself, without helpers or skills.",
}
SUBAGENTS = {"team": "--subagents", "solo": "--no-subagents"}


def prepare(task, workdir):
    source = EVALS / "tasks" / task
    if (source / "generate.py").exists():
        runpy.run_path(str(source / "generate.py"))["generate"](workdir)
    else:
        shutil.copytree(source / "fixture", workdir, dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns("__pycache__"))


def build_command(codex, task, arm, workdir, effort):
    """No --ephemeral: helper tokens are only in the session files it would not write."""
    task_text = (EVALS / "tasks" / task / "prompt.txt").read_text(encoding="utf-8")
    return [codex, "exec", "--json", "-m", MODEL, "--effort", effort, "-s", "workspace-write",
            "--skip-git-repo-check", SUBAGENTS[arm], "-C", str(workdir), f"{PREFIX[arm]}\n\n{task_text}"]


def stop(process):
    """Stop codex and, where the system allows, everything it started."""
    if hasattr(os, "killpg"):
        os.killpg(process.pid, signal.SIGKILL)
    else:
        process.kill()


def parse_events(text):
    """Read `codex exec --json` output; lines that are not events are ignored."""
    found = {"thread_id": None, "usage": None, "spawned": set(), "failed": None, "last_error": None}
    for line in text.splitlines():
        try:
            event = json.loads(line)
            kind, item = event["type"], event.get("item") or {}
        except (ValueError, KeyError, TypeError, AttributeError):
            continue
        if kind == "thread.started":
            found["thread_id"] = event.get("thread_id")
        elif kind == "turn.completed":
            found["usage"] = event.get("usage")
        elif kind == "turn.failed":
            found["failed"] = str((event.get("error") or {}).get("message"))
        elif kind == "error":  # may only be a retry notice, so it does not fail the run by itself
            found["last_error"] = str(event.get("message"))
        elif item.get("type") == "collab_tool_call" and item.get("tool") == "spawn_agent":
            found["spawned"].update(item.get("receiver_thread_ids") or ())
    return found


def run_codex(command, workdir, timeout):
    """Return (parsed events, error text or None)."""
    with tempfile.TemporaryFile("w+", encoding="utf-8", errors="replace") as out, \
            tempfile.TemporaryFile("w+", encoding="utf-8", errors="replace") as err:
        process = subprocess.Popen(command, cwd=workdir, stdin=subprocess.DEVNULL,
                                   stdout=out, stderr=err, start_new_session=True)
        try:
            process.wait(timeout)
            expired = False
        except subprocess.TimeoutExpired:
            stop(process)
            process.wait()
            expired = True
        except KeyboardInterrupt:
            stop(process)
            raise
        out.seek(0)
        err.seek(0)
        events, errors = parse_events(out.read()), err.read()
    if expired:
        return events, f"timeout after {timeout:g}s"
    if events["failed"] or process.returncode or events["usage"] is None:
        detail = events["failed"] or events["last_error"] or errors.strip()[-300:] or "no turn.completed"
        return events, f"error (exit {process.returncode}): {detail[:300]}"
    return events, None


def token_count(usage):
    """Input (cached input included) plus output; None when either is not reported."""
    counts = [(usage or {}).get(key) for key in ("input_tokens", "output_tokens")]
    return None if None in counts else sum(counts)


def helper_threads(home, thread_id, since):
    """{thread id: tokens or None} of every helper of a run, from Codex's session files."""
    helpers = {}
    for path in (home / "sessions").rglob("rollout-*.jsonl") if thread_id else ():
        try:
            if path.stat().st_mtime < since:
                continue
            with path.open(encoding="utf-8") as lines:
                meta = json.loads(next(lines, "{}")).get("payload") or {}
                if meta.get("session_id") != thread_id or meta.get("id") == thread_id:
                    continue
                usage = None
                for line in lines:
                    if '"token_count"' in line:
                        info = (json.loads(line).get("payload") or {}).get("info") or {}
                        usage = info.get("total_token_usage", usage)
            helpers[meta["id"]] = token_count(usage)
        except (OSError, ValueError, KeyError, AttributeError):
            continue
    return helpers


def grade(task, workdir):
    check = EVALS / "tasks" / task / "check.py"
    try:
        result = subprocess.run([sys.executable, "-I", "-B", str(check), str(workdir)],
                                capture_output=True, text=True, timeout=120)
    except subprocess.TimeoutExpired:
        return False, "check timed out"
    lines = (result.stdout.strip() or result.stderr.strip()).splitlines()
    return result.returncode == 0, lines[-1] if lines else "no detail"


def team_note(arm, helpers):
    if arm == "team" and helpers == 0:
        return "team not used"
    if arm == "team" and helpers is None:
        return "team use unknown"
    if arm == "solo" and helpers:
        return "solo used helpers"
    return None


def make_record(task, arm, run_number, events, threads, error):
    ids = events["spawned"] | set(threads)
    # No helper seen proves nothing when the turn never finished.
    helpers = len(ids) if ids or events["usage"] is not None else None
    main_tokens = token_count(events["usage"])
    counts = [threads.get(thread) for thread in ids]
    helper_tokens = None if helpers is None or None in counts else sum(counts)
    total = None if main_tokens is None or helper_tokens is None else main_tokens + helper_tokens
    return {"task": task, "arm": arm, "run": run_number, "error": error, "usage": events["usage"],
            "helpers": helpers, "main_tokens": main_tokens, "helper_tokens": helper_tokens,
            "tokens": total, "note": team_note(arm, helpers)}


def run_one(codex, home, task, arm, run_number, args):
    with tempfile.TemporaryDirectory(prefix="astra-eval-") as workdir:
        prepare(task, workdir)
        command = build_command(codex, task, arm, workdir, args.effort)
        since = time.time() - 60  # slack for coarse file times; threads are matched by id
        started = time.monotonic()
        events, error = run_codex(command, workdir, args.timeout)
        seconds = round(time.monotonic() - started, 1)
        record = make_record(task, arm, run_number, events, helper_threads(home, events["thread_id"], since), error)
        record["wall_seconds"] = seconds
        record["passed"], record["check"] = grade(task, workdir)
    return record


def plan(tasks, arms, runs):
    """Every (task, arm, run), swapping which arm goes first on alternate tasks and runs."""
    return [(task, arm, number) for index, task in enumerate(tasks) for number in range(1, runs + 1)
            for arm in (arms if (index + number) % 2 else arms[::-1])]


def shown(value, pattern="{}"):
    return "n/a" if value is None else pattern.format(value)


def summed(records, key, pattern):
    values = [record[key] for record in records if record[key] is not None]
    if not values:
        return "n/a"
    partial = "" if len(values) == len(records) else f" ({len(values)} of {len(records)} runs)"
    return pattern.format(sum(values)) + partial


def summary(records):
    lines = ["| Task | Arm | Run | Pass | Minutes | Main tokens | Helper tokens | Total tokens | Helpers | Notes |",
             "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for r in records:
        notes = "; ".join(text for text in (r["note"], r["error"], None if r["passed"] else r["check"]) if text)
        cells = (r["task"], r["arm"], r["run"], "error" if r["error"] else "yes" if r["passed"] else "no",
                 shown(r["wall_seconds"] / 60, "{:.1f}"), shown(r["main_tokens"], "{:,}"),
                 shown(r["helper_tokens"], "{:,}"), shown(r["tokens"], "{:,}"), shown(r["helpers"]),
                 " ".join(notes.split()).replace("|", "/")[:160])
        lines.append("| " + " | ".join(str(cell) for cell in cells) + " |")
    lines += ["", "| Arm | Passed | Minutes | Main tokens | Helper tokens | Total tokens | Helpers |",
              "| --- | --- | --- | --- | --- | --- | --- |"]
    for arm in ARMS:
        rows = [dict(r, minutes=r["wall_seconds"] / 60) for r in records if r["arm"] == arm]
        if rows:
            graded = [r for r in rows if not r["error"]]
            errors = len(rows) - len(graded)
            passed = f"{sum(r['passed'] for r in graded)}/{len(graded)}"
            if errors:
                passed += f", {errors} error{'s' if errors > 1 else ''}"
            cells = [arm, passed, summed(rows, "minutes", "{:.1f}")]
            cells += [summed(rows, key, "{:,}") for key in ("main_tokens", "helper_tokens", "tokens")]
            lines.append("| " + " | ".join(cells + [summed(rows, "helpers", "{}")]) + " |")
    lines += ["", "Tokens are input (cached included) plus output. Main tokens come from turn.completed, which leaves "
              "out helpers; helper tokens come from Codex's session files (n/a if unreadable) and may miss a helper "
              "still working when the run ended.",
              "A few runs of three small tasks do not show which arm is better."]
    return "\n".join(lines)


def is_fatal(record):
    """True for a sign-in, usage limit or rate limit error."""
    return bool(record["error"]) and bool(FATAL.search(record["error"]))


def save(path, settings, records):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"settings": settings, "runs": records}, indent=2) + "\n", encoding="utf-8")


def names_from(allowed):
    def parse(text):
        names = [name.strip() for name in text.split(",") if name.strip()]
        if not names or set(names) - set(allowed):
            raise argparse.ArgumentTypeError(f"choose from {', '.join(allowed)}")
        return list(dict.fromkeys(names))
    return parse


def positive(kind):
    def parse(text):
        value = kind(text)
        if not value > 0:
            raise argparse.ArgumentTypeError("must be greater than 0")
        return value
    return parse


def parse_args(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=positive(int), default=1)
    parser.add_argument("--tasks", type=names_from(TASKS), default=list(TASKS))
    parser.add_argument("--arms", type=names_from(ARMS), default=list(ARMS))
    parser.add_argument("--effort", default="medium", help="reasoning effort, the same for both arms")
    parser.add_argument("--timeout", type=positive(float), default=1800, help="seconds per run")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--yes", action="store_true", help="accept the usage, which has no spending cap")
    parser.add_argument("--out", type=Path)
    return parser.parse_args(argv)


def is_windows():
    return os.name == "nt"


def check_installed(codex_home, skills_dir):
    """Return {file: sha256} of the installed team, or stop if it is not this repository's."""
    hashes, wrong = {}, []
    for folder, source, name in MANAGED:
        if is_windows() and name.startswith("hooks/"):  # install.py leaves the hook out there
            continue
        try:
            installed = ((codex_home if folder == "codex" else skills_dir) / name).read_bytes()
        except FileNotFoundError:
            wrong.append(f"{source} (missing)")
            continue
        if installed != (REPO / source).read_bytes():
            wrong.append(f"{source} (different)")
        hashes[source] = hashlib.sha256(installed).hexdigest()
    if wrong:
        sys.exit(f"The installed astra-team does not match this repository: {', '.join(wrong)}. "
                 "Run install.py first.")
    return hashes


def preflight(args):
    """Return the codex program, Codex home and installed hashes, or stop with why a run cannot start."""
    codex = shutil.which("codex")
    if not codex:
        sys.exit("The codex command was not found on PATH.")
    home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex").absolute()
    installed = check_installed(home, Path.home() / ".agents/skills") if "team" in args.arms else None
    return codex, home, installed


def main(argv=None):
    args = parse_args(argv)
    runs = plan(args.tasks, args.arms, args.runs)
    print(f"{len(runs)} runs on your own Codex usage. There is no spending cap: the only limit is the "
          f"timeout of {args.timeout:g}s for each run.")
    if args.dry_run:
        for task, arm, number in runs:
            print(f"Would run {task} / {arm} / run {number}")
        return 0
    if not args.yes:
        print("Nothing was run. Add --yes to start, or --dry-run to see the plan.")
        return 2
    codex, home, installed = preflight(args)
    if "team" in args.arms and not is_windows():
        print("Codex skips the read-only hook unless you have trusted it with /hooks. This runner cannot check that.")
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out = args.out or EVALS / "results" / f"{stamp}.json"
    settings = {"runs": args.runs, "tasks": args.tasks, "arms": args.arms,
                "model": MODEL, "effort": args.effort, "timeout": args.timeout, "installed": installed}
    records, code = [], 0
    for task, arm, number in runs:
        print(f"Running {task} / {arm} / run {number} ...", flush=True)
        records.append(run_one(codex, home, task, arm, number, args))
        if is_fatal(records[-1]):
            settings["stopped_early"] = records[-1]["error"]
            code = 1
        save(out, settings, records)
        if code:
            print(f"Stopped early after {len(records)} of {len(runs)} runs: {records[-1]['error']}")
            break
    print(f"\n{summary(records)}\n\nDetails: {out}")
    return code


if __name__ == "__main__":
    sys.exit(main())
