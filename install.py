#!/usr/bin/env python3
"""Install Astra Team in the user's local Codex configuration."""
from pathlib import Path
import argparse
import hashlib
import json
import datetime
import os
import re
import shlex
import shutil
import tempfile
import tomllib

ROOT = Path(__file__).resolve().parent
TEAM = 'astra-team'
HOOK = 'astra-team-readonly.py'
# Codex reads this as a regex (it has characters beyond names and |), so anchor it.
MATCHER = '^(Bash|apply_patch|Edit|Write|.*spawn_agent)$'
# Matchers this installer wrote before.
OLD_MATCHERS = ('Bash|apply_patch|Edit|Write',)
# Every released version of each file, so upgrades work without a manifest.
KNOWN_HASHES = {
    'SKILL.md': (
        '47a9932e8e7623f5bc942326f133b60e79cea807387dd493dc1ca2bef2354318',
        'd4a85e3c881b11db65fd6ff95dd3f0674b4e05009a749716644c9be3143c69fd',
        '74b429d7419988ab188db1d77c500b7705ab368ce3a6e737debaf5ebed54468b',
        'b3752f331821453bad114487e8c54e42b2e98c2295aa615dc55d48cc4a0e0be7',
        'ba4506168a7b7cc1c5d1e0d6c9a511b73651765ea34de2e581d776fbe33afee0',
        'd0b0470c35f409e0aa2206a09bca7b0ae0b4c5949e182a297592a6b52642a9c0',
    ),
    'astra-team-luna.toml': (
        '5cc97c178bdae706824d0ba27174be2c0628b0cfba806ee1a3bc2c694e62fb25',
    ),
    'astra-team-review.toml': (
        '7d44e69fa7544b750eb175279d9ef5d4e530ff6fa754f2c9ee047545d8d11232',
    ),
    'astra-team-sol.toml': (
        '40ceac1ee5fd64dcb830bc354e5ff225fabaf5ef0a9e871f4847ff9c28701111',
    ),
}

def digest(data):
    return hashlib.sha256(data).hexdigest()

def validate_path(path):
    if any(p.is_symlink() for p in (path, *path.parents)):
        raise ValueError(f"Refusing linked path: {path}")
    if path.exists() and not path.is_file():
        raise ValueError(f"Expected a regular file: {path}")
    for parent in path.parents:
        if parent.exists() and not parent.is_dir():
            raise ValueError(f"Expected a directory: {parent}")

def managed_changes(home, mapping):
    manifest = home / (TEAM + "-manifest.json")
    validate_path(manifest)
    prior = json.loads(manifest.read_text(encoding="utf-8")) if manifest.exists() else {}
    if not isinstance(prior, dict) or (prior and (prior.get("schema") != 1 or not isinstance(prior.get("files"), dict))):
        raise ValueError("Invalid team manifest")
    previous = prior.get("files", {})
    new = {}
    changes = {}
    for dest, src in mapping.items():
        validate_path(dest)
        key = src.relative_to(ROOT).as_posix()
        data = src.read_bytes()
        new[key] = digest(data)
        if dest.exists():
            old = dest.read_bytes()
            if old != data:
                if digest(old) not in (previous.get(key), *KNOWN_HASHES.get(key, ())):
                    raise ValueError(f"Locally customized or unknown file: {dest}")
                changes[dest] = data
        else:
            changes[dest] = data
    record = (json.dumps({"schema": 1, "files": new}, indent=2, sort_keys=True) + "\n").encode()
    if not manifest.exists() or manifest.read_bytes() != record:
        changes[manifest] = record
    return changes

def atomic_write(path, data, mode):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as fp:
        tmp = Path(fp.name)
        fp.write(data)
    try:
        os.chmod(tmp, mode)
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)

def apply_changes(home, changes, dry_run):
    # Preflight every target including the backup parent. Snapshot before writes.
    base = home / (TEAM + "-backups")
    validate_path(base / "check-file")
    originals = {}
    for p in changes:
        validate_path(p)
        originals[p] = (p.read_bytes(), p.stat().st_mode & 0o777) if p.exists() else (None, 0o600)
    if not changes:
        print(TEAM + " already installed; no changes.")
        return
    for p in changes:
        print(("Would update " if dry_run else "Update ") + str(p))
    if dry_run:
        return
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    backup = base / stamp
    # Backup file names mirror the Codex or Claude home, and external skill paths
    # are kept in a separate numbered slot. This directory is private.
    backup.mkdir(parents=True, mode=0o700)
    for i, (p, (data, mode)) in enumerate(originals.items()):
        if data is not None:
            saved = backup / "codex" / p.relative_to(home) if p.is_relative_to(home) else backup / "external" / str(i) / p.name
            saved.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, saved)
    journal = []
    try:
        for p, data in changes.items():
            previous, mode = originals[p]
            # Detect concurrent edits made after snapshot, before replacement.
            validate_path(p)
            if (p.read_bytes() if p.exists() else None) != previous:
                raise ValueError(f"File changed during installation: {p}")
            p.parent.mkdir(parents=True, exist_ok=True)
            atomic_write(p, data, mode)
            journal.append(p)
    except (OSError, ValueError):
        failed = []
        for p in reversed(journal):
            previous, mode = originals[p]
            try:
                # Do not silently overwrite an outside edit after our write.
                if not p.exists() or p.read_bytes() != changes[p]:
                    raise OSError("File no longer matches installer output")
                if previous is None:
                    p.unlink()
                else:
                    atomic_write(p, previous, mode)
            except OSError:
                failed.append(str(p))
        if failed:
            raise OSError(f"Rollback incomplete: {failed}; backup: {backup}")
        print(f"Rolled back written files. Backup: {backup}")
        raise
    print(f"Installed. Backup directory: {backup}\nStart a fresh session to verify.")

MODEL = "gpt-6.3-astra"
BEGIN = "<!-- astra-team:begin -->"
END = "<!-- astra-team:end -->"
BLOCK = f"""{BEGIN}
## Astra Team (default workflow)
Use the $astra-team skill for substantial coding, debugging, research, test and review tasks. GPT-6.3-Astra only plans and decides; it hands each checklist item to a fresh specialist with a brief and the earlier notes: astra-team-luna scouts and runs routine checks, astra-team-sol builds and tests, astra-team-review checks independently. Escalate failures Luna → Sol → Astra. Answer trivial tasks directly. Do not recursively delegate from a worker. Respect project instructions and permissions, avoid overlapping writes, and verify actual results.
{END}"""

def model_config(old):
    parsed = tomllib.loads(old)
    if parsed.get("model_provider", "openai") != "openai":
        raise ValueError("Non-OpenAI model provider is configured; use --keep-model to install roles without changing the model/provider")
    if parsed.get("model") == MODEL:
        return old
    if "model" not in parsed:
        new = f'model = "{MODEL}"\n' + old
    else:
        # Replace only a simple single-line root model assignment; verify the
        # complete parsed configuration is otherwise unchanged before writing.
        hits = list(re.finditer(r'(?m)^([ \t]*model[ \t]*=[ \t]*)(?:"[^"\r\n]*"|\'[^\'\r\n]*\')([ \t]*(?:#[^\r\n]*)?)$', old))
        new = None
        expected = dict(parsed, model=MODEL)
        for hit in hits:
            candidate = old[:hit.start()] + hit.group(1) + f'"{MODEL}"' + hit.group(2) + old[hit.end():]
            try:
                if tomllib.loads(candidate) == expected:
                    if new is not None:
                        raise ValueError("Ambiguous model assignment")
                    new = candidate
            except tomllib.TOMLDecodeError:
                continue
        if new is None:
            raise ValueError("Cannot safely update the existing root model assignment")
    if tomllib.loads(new) != dict(parsed, model=MODEL):
        raise ValueError("Model update would change unrelated config")
    return new

def guidance(old):
    if BEGIN in old or END in old:
        if old.count(BEGIN) != 1 or old.count(END) != 1 or old.index(BEGIN) > old.index(END):
            raise ValueError("Malformed Astra Team guidance block")
        return old[:old.index(BEGIN)] + BLOCK + old[old.index(END)+len(END):]
    return old + ("" if not old or old.endswith("\n\n") else "\n" if old.endswith("\n") else "\n\n") + BLOCK + "\n"

def register_hook(old, script):
    """Return hooks.json text with the read-only hook added; keep everything else."""
    try:
        config = json.loads(old) if old is not None else {}
    except ValueError as e:
        raise ValueError(f"hooks.json is not valid JSON: {e}")
    events = config.get("hooks", {}) if isinstance(config, dict) else None
    groups = events.get("PreToolUse", []) if isinstance(events, dict) else None
    if not isinstance(groups, list) or not all(
            isinstance(g, dict) and isinstance(g.get("hooks"), list)
            and all(isinstance(h, dict) for h in g["hooks"]) for g in groups):
        raise ValueError("hooks.json has an unexpected shape; nothing was changed")
    path = shlex.quote(str(script))
    # A missing script must not block anything: python3 would exit 2, which Codex reads as "block".
    # -I: other files in the hooks folder must not replace standard library modules.
    command = f"[ ! -f {path} ] || python3 -I {path}"
    written = (command, f"[ ! -f {path} ] || python3 {path}")
    found = [(g, h) for g in groups for h in g["hooks"] if HOOK in str(h.get("command"))]
    changed = not found
    for group, hook in found:
        if hook.get("command") == command and group.get("matcher") == MATCHER:
            continue
        if (hook.get("command") in written and group.get("matcher") in (MATCHER, *OLD_MATCHERS)
                and len(group["hooks"]) == 1):
            hook["command"], group["matcher"], changed = command, MATCHER, True
        else:
            print(f"Note: hooks.json has an edited entry for {HOOK}; left as it is.")
    if not changed:
        return old
    if not found:
        groups.append({"matcher": MATCHER, "hooks": [{"type": "command", "command": command}]})
    events["PreToolUse"] = groups
    config["hooks"] = events
    return json.dumps(config, indent=2, ensure_ascii=False) + "\n"

def is_windows():
    return os.name == "nt"

def install(codex_home, skills_dir, keep_model=False, dry_run=False):
    codex_home, skills_dir = [p.expanduser().absolute() for p in (codex_home, skills_dir)]
    copies = {skills_dir/"astra-team"/name: ROOT/name for name in ("SKILL.md", "board.py", "visual-work.md")}
    for role in ("astra-team-luna", "astra-team-sol", "astra-team-review"):
        copies[codex_home/"agents"/f"{role}.toml"] = ROOT/f"{role}.toml"
    windows = is_windows()  # the registered command needs a POSIX shell
    if not windows:
        copies[codex_home/"hooks"/HOOK] = ROOT/HOOK
    changes = managed_changes(codex_home, copies)
    # Preserve both instruction files when present, as override may later be removed.
    files = [codex_home/"AGENTS.md"]
    override = codex_home/"AGENTS.override.md"
    if override.exists() and override.read_text(encoding="utf-8").strip():
        files.append(override)
    for path in files:
        old = path.read_text(encoding="utf-8") if path.exists() else ""
        new = guidance(old)
        if old != new:
            changes[path] = new.encode("utf-8")
    config = codex_home/"config.toml"
    if not keep_model:
        old = config.read_text(encoding="utf-8") if config.exists() else ""
        new = model_config(old)
        if new != old:
            changes[config] = new.encode("utf-8")
    if windows:
        print("Windows: the read-only hook is not installed; read-only helpers rely on instructions there.")
    else:
        hooks = codex_home/"hooks.json"
        validate_path(hooks)
        old = hooks.read_text(encoding="utf-8") if hooks.exists() else None
        new = register_hook(old, codex_home/"hooks"/HOOK)
        if new != old:
            changes[hooks] = new.encode("utf-8")
    apply_changes(codex_home, changes, dry_run)
    if not dry_run and not windows:
        print("The read-only hook does nothing yet: Codex skips it until you review and trust it with /hooks.")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--codex-home", type=Path, default=Path(os.environ.get("CODEX_HOME") or Path.home()/".codex"))
    parser.add_argument("--skills-dir", type=Path, default=Path.home()/".agents/skills")
    parser.add_argument("--keep-model", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    ns = parser.parse_args()
    try:
        install(ns.codex_home, ns.skills_dir, ns.keep_model, ns.dry_run)
    except (OSError, ValueError) as e:
        parser.exit(1, f"Install stopped: {e}\n")

if __name__ == "__main__":
    main()
