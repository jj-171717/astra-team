import json
import os
from pathlib import Path
import subprocess
import sys
import unittest

HOOK = Path(__file__).resolve().parent / "astra-team-readonly.py"
TMPDIR = "/var/tmp/astra-hook-test"
READ_ONLY = ("astra-team-luna", "astra-team-review")

ALLOWED = [
    "", "ls -la", "cat a.py | head -20", "grep -rn TODO src", "rg -i 'rm -rf' .",
    'grep ">" f', "grep '>>' f", r"grep \> f", 'grep "rm -rf" f', 'echo "a; rm x"',
    "echo 'a && rm x'", 'echo "$HOME > x"', "ls # > x; rm y", 'git log --grep="> x"',
    "python3 -m unittest discover -s tests -v", "pytest -q 2>&1 | tail -5", "npm test",
    "npm run build", "cargo test", "pip list", "pip show requests", "uv run pytest",
    "make test > /dev/null 2>&1", "cmd &>/dev/null", "cmd >&2", "cmd 2>/dev/stderr",
    "pytest > /tmp/out.log", 'pytest > "$TMPDIR/out.log"', "pytest >> ${TMPDIR}/out.log",
    f"pytest > {TMPDIR}/out.log", "wc -l < input.txt", "cat <<EOF\nrm -rf / > x\nEOF",
    "python3 - <<'EOF'\nprint(1 > 0)\nEOF", "echo $((2 > 1))", "[[ $a > $b ]] && echo yes",
    "(cd src && ls)", "echo $(git rev-parse HEAD)", "command -v rm", "timeout 30 pytest",
    "env FOO=1 pytest", "FOO=1 ls", "find . -name '*.py'", "find . -exec grep -l x {} +",
    "find . -exec cat {} \\;", "sed -n '1,5p' f", "sed -e 's/a/i/' f", "perl -ne 'print' f",
    "git status", "git -C sub log --oneline", "git -c color.ui=never diff", "git --no-pager show HEAD",
    "git blame f", "git branch", "git branch -a -v", "git branch --contains HEAD", "git branch --list 'x*'",
    "git tag", "git tag -l 'v*'", "git remote -v", "git remote get-url origin", "git stash list",
    "git stash show -p", "git config --list", "git config --get user.name", "git config user.name",
    "mkdir -p /tmp/work", "mkdir -m 700 /tmp/work", "touch /tmp/a /tmp/b", "rm -rf /tmp/work",
    "cp /tmp/a /tmp/b", "ls | tee /tmp/list.txt", "ls | tee /dev/null", "chmod +x /tmp/run.sh",
    "truncate -s 0 /tmp/a", "dd if=data of=/dev/null", "rm $TMPDIR/x", "bash -c 'ls | wc -l'",
    "bash run_tests.sh", "xargs grep foo < list.txt", "echo rm",
]

BLOCKED = [
    "rm x", "/bin/rm x", "rmdir d", "mv a b", "cp a b", "ln -s a b", "touch x", "mkdir d",
    "truncate -s 0 x", "dd if=a of=b", "install a b", "chmod +x f", "chmod -x f", "chown me f",
    "ls | tee out", "patch -p1 < d.diff", "cp /tmp/x .", "rm /tmp/../etc/x",
    "rm /tmp/", "rm -rf /tmp/a b", "cp -t . /tmp/a", "cp --target-directory=. /tmp/a",
    "ls; rm x", "ls && rm x", "ls || rm x", "ls | xargs rm", "sleep 1 & rm x", "ls\nrm x",
    "(rm x)", "echo $(rm x)", "echo `rm x`", 'echo "$(rm x)"', 'echo "`rm x`"', "cat <(rm x)",
    "cat <<EOF\n$EOF\nEOF\nrm x", "A=1 rm x", "A=$(rm x)", "sudo rm x", "sudo -u root rm x",
    "env A=1 rm x", "time rm x", "nohup rm x", "command rm x", "xargs -n 1 rm", "xargs -I {} rm {}",
    "timeout 5 rm x", "timeout -s KILL 5 rm x", "if true; then rm x; fi", "for f in *; do rm $f; done",
    "{ rm x; }", "case a in a) rm x;; esac", r"\rm x", "'rm' x",
    "sed -i s/a/b/ f", "sed -i.bak s/a/b/ f", "sed -Ei s/a/b/ f", "sed --in-place s/a/b/ f",
    "perl -pi -e s/a/b/ f", "perl -i -pe s/a/b/ f",
    "find . -name '*.pyc' -delete", "find . -exec rm {} \\;", "find . -execdir mv {} x +",
    "git commit -m x", "git push", "git checkout .", "git reset --hard", "git clean -fd", "git add .",
    "git -C sub commit", "git -c a.b=c push", "git branch new", "git branch -D old", "git tag v1",
    "git tag -d v1", "git remote add o url", "git stash", "git stash pop", "git config user.name me",
    "git config --unset a.b", "git diff --output=patch.diff", "git worktree add w",
    "pip install x", "pip3 uninstall x", "uv pip install x", "uv add x", "npm i x", "npm ci",
    "npm publish", "npm --prefix web install", "pnpm add x", "yarn", "brew install x",
    "apt install x", "apt-get remove x", "cargo publish", "gem install x", "python3 -m pip install x",
    "echo a > f", "echo a >> f", "cmd &> f", "cmd >| f", "cmd 2> err.log", "cmd >& f", "> f",
    "cat <> f", "echo a > /tmp/../f", "echo a >f 2>&1", '[ 1 ] > "f"', "echo a > $OUT",
    "bash -c 'rm x'", 'sh -c "echo hi > f"', "bash -lc 'git push'", "zsh -c \"bash -c 'rm x'\"",
    "bash <<EOF\nrm x\nEOF", "eval 'rm x'",
    'echo "unterminated', "echo 'unterminated", "echo $(ls", "echo `ls",
]

# One row per review finding: (finding, commands that must be blocked).
MISSED = [
    ("unquoted heredoc expands", [
        "cat <<EOF\n$(rm x)\nEOF", "cat <<EOF\n`rm x`\nEOF", "cat <<-EOF\n\t'$(rm x)'\n\tEOF",
        "cat <<EOF > /tmp/a\nv: \"$(echo hi > f)\"\nEOF", "cat <<EOF\n$(( $(rm x) + 1 ))\nEOF"]),
    ("redirect after ]]", [
        "[[ -n a ]] > f", "[[ -n a ]]>f", "if [[ a > b ]] > f; then :; fi", "[[ a ]] && rm x",
        "[[ a ]]; rm x", "[[ a ]]\nrm x", "echo $([[ a ]]) > f", "[[ $x == \"]]\" ]] > f",
        "[[ -n $(rm x) ]]", "[[ a"]),
    ("wrappers", [
        "nice rm x", "nice -n 5 rm x", "nice -5 rm x", "stdbuf -oL rm x", "stdbuf -o L rm x",
        "setsid rm x", "ionice -c 3 rm x", "busybox rm x", "busybox sh -c 'rm x'"]),
    ("xargs long option", ["ls | xargs --max-args 1 rm", "ls | xargs --max-args=1 rm"]),
    ("function keyword", ["function f { rm x; }", "function f() { rm x; }"]),
    ("package installs", [
        "pip3.12 install x", "pip3.12 uninstall x", "yarn global add x", "apt -o A=1 install x",
        "apt-get -t stable install x", "bun add x", "poetry add x"]),
    ("downloads", [
        "curl -o f http://x", "curl -sSLo f http://x", "curl -of http://x", "curl --output f http://x",
        "curl --output=f http://x", "curl -O http://x/a", "curl --remote-name http://x/a",
        "curl --output-dir /tmp/d -o ../../f http://x", "wget http://x/a", "wget -q http://x/a",
        "wget -O f http://x", "wget --output-document=f http://x", "wget -P . http://x",
        "wget -o log -O - http://x"]),
    ("archives", [
        "tar -xf a.tar", "tar xzf a.tgz", "tar -xzf a.tgz -C src", "tar --extract -f a.tar",
        "tar -C /tmp/../x -xf a.tar", "unzip a.zip", "unzip -o a.zip -d out"]),
    ("sort -o", ["sort -o f f", "sort -uo f f", "sort --output=f f"]),
    ("awk in place", ["awk -i inplace 1 f", "gawk -i inplace '{print}' f", "gawk --include=inplace 1 f"]),
    ("shred and unlink", ["shred f", "shred -n 3 -u f", "unlink f"]),
    ("arithmetic is not a hiding place", ["((ls); (rm x))", "echo \"$(( $(rm x) ))\""]),
    ("git writes", [
        "git reflog expire --all", "git reflog delete HEAD@{1}", "git worktree remove w",
        "git submodule update --init"]),
    ("cp and mv destinations", [
        "cp -r /tmp/a .", "cp -t . /tmp/a", "cp -rt src /tmp/a", "cp a /tmp/../b", "cp /tmp/a",
        "mv a /tmp/b", "mv /tmp/a b"]),
    ("documented limits", ["echo a > $out", "cd /tmp && rm -rf work"]),
    ("shell reading stdin or interactive", [
        "bash", "sh", "zsh", "dash", "ksh", "bash -i", "bash -l", "bash -s", "bash -", "bash --",
        "bash --norc", "bash -o pipefail", "bash --rcfile f", "bash <<< 'rm x'", "sh -s <<< 'rm x'",
        "bash -s arg <<< 'ls'", "echo 'rm x' | sh", "echo 'rm x' | bash -s -- a", "bash < run.sh",
        "bash /dev/stdin < f", "bash <<EOF <<< 'rm x'\nls\nEOF", "bash -s a <<EOF\nrm x\nEOF",
        "ksh -c 'rm x'", "bash -c -o pipefail 'rm x'", "bash -c 'bash'", "nice sh", "ls | xargs bash"]),
    ("git symbolic-ref writes", [
        "git symbolic-ref HEAD refs/heads/x", "git symbolic-ref -d HEAD", "git symbolic-ref --delete HEAD",
        "git symbolic-ref -m msg HEAD refs/heads/x", "git symbolic-ref",
        "git diff-tree --output=f HEAD"]),
]

# (finding, commands that must be allowed).
FALSE_BLOCKS = [
    ("< and > inside [[ ]]", [
        "if [[ a > b ]]; then echo; fi", "while [[ a < b ]]; do :; done", "! [[ a > b ]]",
        "{ [[ a > b ]]; }", "[[ a > b && c < d ]]", "[[ -n a || c > d ]]", "[[ (a > b) || c ]]",
        "[[ ((a > b)) ]]", "[[ -n a &&\n b > c ]]", "echo $([[ a > b ]] && echo y)",
        "[[ -n a ]] 2>/dev/null"]),
    ("nested arithmetic", [
        "echo $(( $(wc -l < f) > 3 ))", "echo $(( (2 > 1) + (3 > 2) ))", "(( (a > b) && c ))",
        "echo \"$(( 2 > 1 ))\"", "for ((i=0; i<3; i++)); do echo $i; done"]),
    ("quoted heredoc is text", [
        "cat <<'EOF'\n$(rm x)\nEOF", 'cat <<"EOF"\n`rm x`\nEOF', "cat <<\\EOF\n$(rm x)\nEOF",
        "cat <<EOF\n\\$(rm x) $HOME $(date)\nEOF"]),
    ("read-only git", [
        "git for-each-ref", "git ls-remote origin", "git reflog", "git reflog show HEAD",
        "git worktree list", "git submodule status", "git submodule", "git check-ignore -v f",
        "git name-rev HEAD", "git count-objects -v"]),
    ("cp into a temporary directory", [
        "cp secret /tmp/x", "cp -r . /tmp/review", "cp a b /tmp/", "cp -t /tmp/d a b",
        "cp --target-directory=/tmp/d a", "cp a $TMPDIR"]),
    ("harmless forms of new rules", [
        "curl http://x", "curl -sI http://x", "curl -s -o /dev/null -w '%{http_code}' http://x",
        "curl -o /tmp/a http://x", "curl -o - http://x", "curl --output-dir /tmp -O http://x/a",
        "curl -H 'Accept: o' -d o=1 http://x", "wget -qO- http://x", "wget -O /tmp/a http://x",
        "wget -P /tmp http://x", "wget --spider http://x", "tar -tf a.tar", "tar tzf a.tgz",
        "tar -xzf a.tgz -C /tmp/x", "tar xf a.tar -C/tmp/x", "tar -xOf a.tar f", "unzip -l a.zip",
        "unzip a.zip -d /tmp/x", "unzip -p a.zip f", "sort -t o -k 2 f", "sort -o /tmp/s f",
        "awk -i lib 1 f", "shred /tmp/a", "nice -n 5 pytest", "stdbuf -oL make test",
        "pip3.12 list", "poetry run pytest", "bun test"]),
    ("shells with visible commands", [
        "bash --version", "bash --help", "sh --version", "bash script.sh", "bash -c 'ls'",
        "bash -lc 'pytest'", "bash -euo pipefail run.sh", "bash -x run.sh < input", "bash -- run.sh",
        "bash run.sh -c 'rm is only an argument'", "bash -s <<EOF\nls\nEOF", "bash <<EOF\nls\nEOF",
        "bash -i -c 'ls'", "command -v bash", "which sh"]),
    ("read-only git plumbing", [
        "git show-ref", "git show-ref --verify refs/heads/main", "git diff-tree -r HEAD",
        "git symbolic-ref HEAD", "git symbolic-ref --short HEAD", "git symbolic-ref -q --short HEAD"]),
    ("everyday commands", [
        "pytest", "npm test", "cargo test", "make test", "find . -exec grep x {} \\;",
        "awk '$1 > 5' f", "pytest 2>&1", "git log --format='%h > %s'"]),
]


def run_hook(stdin):
    env = dict(os.environ, TMPDIR=TMPDIR)
    return subprocess.run([sys.executable, str(HOOK)], input=stdin, capture_output=True,
                          text=True, env=env)


def call(tool, tool_input, agent=None):
    data = {"tool_name": tool, "tool_input": tool_input}
    if agent is not None:
        data["agent_type"] = agent
    return run_hook(json.dumps(data))


def run_command(command, agent="astra-team-luna"):
    return call("Bash", {"command": command}, agent)


class ReadOnlyHookTests(unittest.TestCase):
    def test_allowed(self):
        for command in ALLOWED:
            with self.subTest(command=command):
                result = run_command(command)
                self.assertEqual((result.returncode, result.stderr), (0, ""))

    def test_blocked(self):
        for command in BLOCKED:
            with self.subTest(command=command):
                result = run_command(command)
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertEqual(len(result.stderr.strip().splitlines()), 1)

    def test_review_findings_blocked(self):
        for finding, commands in MISSED:
            for command in commands:
                with self.subTest(finding=finding, command=command):
                    self.assertEqual(run_command(command).returncode, 2)

    def test_review_findings_allowed(self):
        for finding, commands in FALSE_BLOCKS:
            for command in commands:
                with self.subTest(finding=finding, command=command):
                    result = run_command(command)
                    self.assertEqual((result.returncode, result.stderr), (0, ""))

    def test_both_read_only_roles_cannot_edit(self):
        for agent in READ_ONLY:
            for tool in ("apply_patch", "Edit", "Write"):
                with self.subTest(agent=agent, tool=tool):
                    result = call(tool, {"command": "*** Begin Patch"}, agent)
                    self.assertEqual(result.returncode, 2)
                    self.assertIn(tool, result.stderr)
            for command in ("apply_patch <<'P'\n*** Begin Patch\nP", "applypatch x", "bash -lc 'apply_patch x'", "rm x"):
                with self.subTest(agent=agent, command=command):
                    self.assertEqual(run_command(command, agent).returncode, 2)
            self.assertEqual(run_command("ls", agent).returncode, 0)

    def test_read_only_roles_cannot_delegate(self):
        for tool in ("collaborationspawn_agent", "spawn_agent"):
            for agent in READ_ONLY:
                with self.subTest(agent=agent, tool=tool):
                    self.assertEqual(call(tool, {}, agent).returncode, 2)
            for agent in (None, "astra-team-sol"):
                with self.subTest(agent=agent, tool=tool):
                    self.assertEqual(call(tool, {}, agent).returncode, 0)

    def test_everyone_else_is_never_blocked(self):
        for agent in (None, "astra-team-sol", "worker", "default", "explorer", "", 5, ["astra-team-luna"]):
            for tool, tool_input in (("Bash", {"command": "rm -rf x"}), ("Bash", {"command": "echo 'open"}),
                                     ("Bash", None), ("apply_patch", {"command": "x"}), (None, None)):
                with self.subTest(agent=agent, tool=tool, tool_input=tool_input):
                    result = call(tool, tool_input, agent)
                    self.assertEqual((result.returncode, result.stdout, result.stderr), (0, "", ""))

    def test_malformed_input_without_a_read_only_role_is_allowed(self):
        for stdin in ("", "not json", "{}", "[]", "null", '"astra-team-luna"', '{"agent_type": '):
            with self.subTest(stdin=stdin):
                result = run_hook(stdin)
                self.assertEqual((result.returncode, result.stderr), (0, ""))

    def test_unreadable_call_from_a_read_only_role_is_blocked(self):
        for extra in ({}, {"tool_name": "Bash"}, {"tool_name": "Bash", "tool_input": {}},
                      {"tool_name": "Bash", "tool_input": {"command": 5}}):
            with self.subTest(extra=extra):
                self.assertEqual(run_hook(json.dumps(dict(extra, agent_type="astra-team-review"))).returncode, 2)

    def test_other_tools_are_left_alone(self):
        self.assertEqual(call("mcp__x__read", {}, "astra-team-luna").returncode, 0)


if __name__ == "__main__":
    unittest.main()
