#!/usr/bin/env python3
"""Install Astra Team in the user's local Codex configuration."""
from pathlib import Path
import argparse
import datetime
import os
import re
import shutil
import tempfile
import tomllib

ROOT = Path(__file__).resolve().parent
MODEL = "gpt-6.3-astra"
BEGIN = "<!-- astra-team:begin -->"
END = "<!-- astra-team:end -->"
BLOCK = f"""{BEGIN}
## Astra Team (default workflow)
Use the $astra-team skill for substantial coding, debugging, research, test and review tasks. GPT-6.3-Astra leads and decides; use the named astra-team-luna role for discovery and routine checks, astra-team-sol for implementation and behavioral tests, and astra-team-review for independent review. Escalate failures Luna → Sol → Astra. Answer trivial tasks directly. Do not recursively delegate from a worker. Respect project instructions and permissions, avoid overlapping writes, and verify actual results.
{END}"""

def model_config(old):
    parsed = tomllib.loads(old)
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

def install(codex_home, skills_dir, keep_model=False, dry_run=False):
    codex_home, skills_dir = [p.expanduser().absolute() for p in (codex_home, skills_dir)]
    copies = {skills_dir/"astra-team/SKILL.md": ROOT/"SKILL.md"}
    for role in ("astra-team-luna", "astra-team-sol", "astra-team-review"):
        copies[codex_home/"agents"/f"{role}.toml"] = ROOT/f"{role}.toml"
    changes = {}
    for dest, src in copies.items():
        data = src.read_bytes()
        if dest.exists() and dest.read_bytes() != data:
            raise ValueError(f"Different file already exists: {dest}")
        if not dest.exists():
            changes[dest] = data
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
    for p in changes:
        if any(part.is_symlink() for part in (p, *p.parents)):
            raise ValueError(f"Refusing to edit linked path: {p}")
    if not changes:
        print("Astra Team already installed; no changes.")
        return
    for p in changes:
        print(("Would update " if dry_run else "Update ") + str(p))
    if dry_run:
        return
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    backup = codex_home/"astra-team-backups"/stamp
    backup.mkdir(parents=True, mode=0o700)
    for p in changes:
        if p.exists():
            saved = backup / ("codex" if p.is_relative_to(codex_home) else "skills") / p.relative_to(codex_home if p.is_relative_to(codex_home) else skills_dir)
            saved.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, saved)
    for p, data in changes.items():
        p.parent.mkdir(parents=True, exist_ok=True)
        mode = p.stat().st_mode & 0o777 if p.exists() else 0o600
        with tempfile.NamedTemporaryFile(dir=p.parent, delete=False) as fp:
            tmp = Path(fp.name)
            fp.write(data)
        try:
            os.chmod(tmp, mode)
            os.replace(tmp, p)
        finally:
            tmp.unlink(missing_ok=True)
    print(f"Installed. Backup directory: {backup}\nStart a fresh Codex session to verify.")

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
