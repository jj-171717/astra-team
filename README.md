# Astra Team

Codex-native counterpart to [Opus Team](https://github.com/jj-171717/opus-team). It works like a small team:

- **Astra is the boss.** It writes a checklist, hands out each job and makes the final decision. It does not search, build or test itself, except for visual work, where it owns the look.
- **Luna scouts.** The cheapest model searches and runs routine checks.
- **Sol builds.** A separate Sol reviews risky or multi-file work.
- **Every helper starts fresh.** It gets a brief and the notes from earlier jobs, does one job, and hands back its own notes.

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

The routing is instruction-driven. Role files request explicit model settings; execution follows the installed Codex client's capabilities and your existing account and sandbox. No paid fallback, guaranteed cache hit, or guaranteed quota savings. Read-only roles are instructions, not a separate sandbox boundary.

## Validation

```sh
python3 -m unittest -v test_install
```

This checks dry-run, configuration preservation, idempotency, conflicts, override handling, and agent model definitions. Live subagent behavior depends on your actual client and credentials and is not demonstrated by installer tests.

Official docs: [Subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents), [AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md), [Skills](https://learn.chatgpt.com/docs/build-skills).

## v1.1 improvements

The installer records hashes for safe upgrades, preserves customized files, and rolls back already-written files if a later write fails. Backups remain available for recovery.

A custom non-OpenAI provider is never silently switched: install with `--keep-model` first and select an Astra-compatible provider/model in your client if desired. Worker model availability depends on the active provider.


## Racing benchmarks

- **GPT-6.3-Astra short-prompt rematch:** [report, screenshots and source](short-prompt-63/short-prompt-benchmark.md) · [play both games](https://jj-171717.github.io/astra-team/short-prompt-63/). A = Team; B = Solo. Different open-ended game designs; the prompt omitted the original fixed checklist, so no comparable 100/100 score is claimed.
- **GPT-6.2-Astra full-prompt rematch:** [report](stormline-benchmark.md) · [play both](https://jj-171717.github.io/astra-team/). Previous results remain intact.
- **First 3D round (GPT-6.2-Astra):** [report](racing-pro-benchmark.md).

Both GPT-6.2 rounds passed the same 20 checks in both arms. The owner preferred the solo graphics in the first round and the team graphics in the rematch. In the 6.3 trial the team took 648 seconds and solo took 451. Token and cost savings have not been measured. All of these runs used earlier versions of the skill.
