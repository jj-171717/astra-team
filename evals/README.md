# Team vs solo

Runs the same three tasks in `codex exec` with the Astra Team skill and with GPT-6.3-Astra alone, then grades each result with a check the agent is not given.

| Task | What it asks for |
| --- | --- |
| `bug` | Fix a bug described only by its symptom, in a package whose tests pass |
| `feature` | Add two command line options, with docs and tests |
| `search` | Find five exact facts in a generated 300-file codebase and its logs |

Install the skill first (`python3 install.py`), trust the hook with `/hooks` in Codex, and sign in. Then:

```sh
python3 evals/run.py --dry-run
python3 evals/run.py --yes
python3 evals/run.py --yes --runs 3 --tasks bug,search --arms team,solo
```

**This spends your own Codex usage, and there is no spending cap.** The only limit is `--timeout` (default 1800 seconds) for each run. The defaults are 6 runs. Results are saved to `evals/results/`.

Both arms use `-m gpt-6.3-astra`, the same `--effort` (default `medium`) and `-s workspace-write`. The team arm adds `--subagents`, the solo arm `--no-subagents`.

Before a team run, the runner checks that the installed skill files (in `~/.agents/skills`), agents and hook (in `CODEX_HOME`) are the same as this repository's. If one is missing or different it stops; run `python3 install.py`. Their sha256 hashes are saved with the results.

## Reading the result

- "N errors" counts runs that ended in a failed turn, no result or a timeout. They are not counted as passed or failed tasks, but their reported time and tokens are in the totals.
- A sign-in, usage limit or rate limit error stops the whole session. Finished runs are saved.
- "team not used" means the team run started no helper, so it did not test the team.
- "n/a" means the value could not be read. A partial total says how many runs it covers.
- **Main tokens** come from `turn.completed`, which leaves out helpers (checked with Codex 0.180.0).
- **Helper tokens** come from Codex's session files in `CODEX_HOME/sessions`, whose format is not a public interface. A helper still working when a run ended may be under-counted. If they cannot be read, the total is n/a, not the main tokens alone.
- A few runs of small tasks cannot show which arm is better. Use several `--runs` and read the failures.

## Limits

- Runs are not `--ephemeral`, so that helper tokens can be read. They stay in your Codex session history.
- Codex silently skips a hook you have not trusted. The runner cannot check that and never uses `--dangerously-bypass-hook-trust`.
- Runs use your own Codex config, rules and `AGENTS.md` in both arms. The installer's `AGENTS.md` block asks for the team by default; the solo arm overrides it in the prompt and with `--no-subagents`. A config that enables `features.multi_agent_v2` takes precedence over that flag; such a run is marked "solo used helpers".
- The agent can read this folder, answers and all. The sandbox is never bypassed.
- The hidden checks run the code the agent wrote, on your machine.
