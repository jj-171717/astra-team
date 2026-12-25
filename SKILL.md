---
name: astra-team
description: Route substantial Codex work through GPT-6.3-Astra as lead, GPT-6-Luna for discovery and mechanical checks, and GPT-6.2-Sol for implementation and verification. Use for multi-step coding, debugging, research, testing, and review.
---

# Astra Team

Astra (the main Codex session) owns the goal, architecture, plan, acceptance checks, integration and final decision. Answer trivial tasks directly. For significant tasks, use the native subagent tools and these named roles:

| Stage | Owner | Deliverable |
| --- | --- | --- |
| Plan | GPT-6.3-Astra (main) | Concise acceptance checks and dependencies |
| Search | astra-team-luna | Exact paths, symbols, facts, errors |
| Edit | astra-team-sol | Bounded patch, targeted regression tests |
| Test | astra-team-luna for routine checks; astra-team-sol for behavioral tests | Commands, actual results, blockers |
| Review | astra-team-review (Sol), then Astra | Independent findings and final acceptance |

Use the installed roles and their explicit model settings, not anonymous agents inheriting Astra for routine work. If the role or its model is unavailable, report it and use the smallest available authorized alternative (Sol for Luna; Astra for Sol). Do not claim a model switch or delegation that did not occur. If the main session is not Astra, tell the user rather than claiming otherwise.
For each worker give a compact packet: goal, exact scope and files, constraints, acceptance checks, required evidence. Read project guidance first. If a team handoff file is required by the project, read and update it according to those project rules. Reuse an existing worker for a related follow-up when useful; avoid sending the entire chat to every worker.

Keep one worker active by default; use two only for genuinely independent work with a clear benefit. Allow only one writer on overlapping files; serialize shared GUI, live integration and resource-intensive tests. Never start multiple copies of a memory-heavy application just for parallel QA. Workers do not recursively delegate. Respect existing model, permission and project overrides; no deployment, publication, paid API fallback or permission expansion without authorization.

## Route only the work that is necessary
Search-only tasks use Luna. Scoped edits use Sol with testing evidence. Independent review is for risky, multi-file, or release-critical changes, not every routine fix. Do not automatically run every stage. Verify the actual model and role through the client when possible; project and provider overrides can change the result. If the selected provider cannot serve the requested model family, report that limitation rather than substituting silently.

## Escalation
1. Luna reports failed or ambiguous checks to Sol with evidence instead of guessing.
2. Sol reproduces and fixes the issue, then reruns the targeted check. If one focused repair fails, the issue is high risk, or requirements conflict, escalate the diff and evidence to Astra.
3. Astra chooses the next smallest justified step; stop when the acceptance criteria are met or a real blocker prevents progress. Do not retry indefinitely.

Verify the result at the actual entry point the user uses, not just via static inspection. Astra checks changed behavior and the final diff. Mark failed and unrun checks separately. Keep logs short and reference evidence rather than reprinting it. Report models actually used, changes, verified tests, and blockers. Keep reusable context compact and avoid unsupported promises of cache hits, quota savings or costs.
