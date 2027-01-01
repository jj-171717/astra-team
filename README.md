# Astra Team 4.0.0

Codex-native counterpart to [Opus Team](https://github.com/jj-171717/opus-team). It works like a small team:

- **Astra is the boss.** It writes a checklist, hands out each job and makes the final decision. It coordinates the work and owns the visual direction.
- **Luna scouts.** The cheapest model searches and runs routine checks.
- **Sol builds.** A separate Sol reviews risky or multi-file work.
- **Every helper starts fresh.** It gets a brief and the notes from earlier jobs, does one job, and hands back its own notes.

## Browser games

See [the web-game pilot](WEB-GAMES.md) for a single-owner creative pass,
live browser checks and a blind rematch. It is separate from the Unity route.

## Research, testing and repair in 4.0.0

Every new team task starts with the existing scout. The planner maps 28 job
briefs onto the three native workers. A routine lookup uses the scout's answer
directly. The lead chooses only the work the task requires. Effort tiers guide
the brief. Native model settings stay in their existing agent files.

    S="$HOME/.agents/skills/astra-team"
    python3 -B "$S/roster.py" verify "${CODEX_HOME:-$HOME/.codex}/agents"
    python3 -B "$S/team.py" plan bug --run order-12 --details

These commands check installed definitions and show a plan. The host launches
workers. Read the [research guide](RESEARCH.md) to record the handoff.
Use the same run ID for research, implementation and retries. Follow the
[repair procedure](TESTING.md) to pin the focused test and regression
suite. Each repair needs a new revision. Before delivery run
`python3 -B "$S/loop.py" verify SID` from the project root.

The [project board](COORDINATION.md) tracks dependencies, worktrees,
file ownership, decisions, approval and live status. Use `board.py status --watch`
for the local progress display. The board is shared across teams. The research,
usage, route and loop databases are separate. No background job runs.

A pass may use Eco, Balanced or Performance with estimated worker allowances
of 14k, 36k or 90k tokens. Use one 2,000-token claim per worker, including
the scout. If a measured matched Opus baseline exists, preview with
`--opus-usd BASELINE --estimate-usd ESTIMATE` and reserve with `--book KEY`.
Use a separate key for research. Only dispatch on a reservation or an explicit
unpriced dispatch. The 49% planning ceiling applies to all booked estimates
combined. It cannot enforce provider billing. Never infer prices from tokens.

See [evaluation](EVALUATION.md) for the separate performance target.
**Live quality and cost are unverified.** Run development checks from the
repository root using the reviewed [test plan](loop-tests.json).

## Install for all local Codex projects

Requires Python 3.11+ and a Codex client that supports custom agents and the selected models.

```sh
git clone https://github.com/jj-171717/astra-team.git
cd astra-team
python3 install.py --dry-run
python3 install.py
```

The installer copies the skill to the personal skills directory and the custom agents to the Codex home. It adds a small global guidance block without erasing existing instructions and sets the default main model to GPT-6.3-Astra. It does not change reasoning defaults, permissions or other settings; existing files are backed up. It refuses to overwrite different skill/agent definitions. Use `--keep-model` to skip model configuration, `--codex-home PATH` for another Codex config directory, and `--skills-dir PATH` for an alternate user skills directory.

Open a fresh Codex session; select Astra if a project/client overrides the default. Invoke `$astra-team` explicitly or ask for a scoped task and check the subagents list (CLI: `/subagents`) for the named roles and models. A smoke test in a disposable repo should show Luna locate a symbol, Sol implement a small testable change and the reviewer find or rule out an actual problem. This does not change other computers, ChatGPT web chats, or managed cloud configs.

The routing is instruction-driven. Role files request explicit model settings; execution follows the installed Codex client's capabilities and your existing account and sandbox. No paid fallback, guaranteed cache hit, or guaranteed quota savings.

## Read-only helpers

A hook stops the scout and the reviewer from editing files, starting other agents and running common file-changing shell commands such as `rm`, `sed -i`, `git commit` and `>` redirects. Shell writes under `/tmp` are allowed. It does not affect Astra, the builder or your other agents.

**The hook does nothing until you trust it.** After installing, open Codex, run `/hooks`, then review and trust the Astra Team hook. Until then, Codex skips it. The trust covers the hook's entry in `hooks.json`, not the script, so later updates to the script run without asking you again.

This guards against accidents. It is not a security sandbox: a script or `python -c` can still write files. On Windows the hook is not installed, so the read-only roles rely on their instructions there.

## Does it save usage?

Not measured yet. [evals/](evals/README.md) compares the team with Astra working alone on three small tasks, and records tokens, time and pass or fail. It uses your own Codex usage, and Codex has no spending cap for these runs.

```sh
python3 evals/run.py --dry-run
```

## Validation

```sh
python3 -m unittest discover -v
```

This checks the installer, the read-only hook and the eval runner. Live subagent behavior depends on your actual client and credentials and is not demonstrated by installer tests.

Official docs: [Subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents), [AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md), [Skills](https://learn.chatgpt.com/docs/build-skills).

## v1.1 improvements

The installer records hashes for safe upgrades, preserves customized files, and rolls back already-written files if a later write fails. Backups remain available for recovery.

A custom non-OpenAI provider is never silently switched: install with `--keep-model` first and select an Astra-compatible provider/model in your client if desired. Worker model availability depends on the active provider.


## Racing benchmarks

- **GPT-6.3-Astra short-prompt rematch:** [report, screenshots and source](short-prompt-63/short-prompt-benchmark.md) · [play both games](https://jj-171717.github.io/astra-team/short-prompt-63/). A = Team; B = Solo. Different open-ended game designs; the prompt omitted the original fixed checklist, so no comparable 100/100 score is claimed.
- **GPT-6.2-Astra full-prompt rematch:** [report](stormline-benchmark.md) · [play both](https://jj-171717.github.io/astra-team/). Previous results remain intact.
- **First 3D round (GPT-6.2-Astra):** [report](racing-pro-benchmark.md).

Both GPT-6.2 rounds passed the same 20 checks in both arms. The owner preferred the solo graphics in the first round and the team graphics in the rematch. In the 6.3 trial the team took 648 seconds and solo took 451. Token and cost savings have not been measured. All of these runs used earlier versions of the skill.

## Project coordination

See [the local board guide](COORDINATION.md) for worktrees, checkpoints, live status and independent acceptance.
