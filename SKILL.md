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

## Visual and creative quality gate

For visual-first work (graphics, art, models, scenes, game presentation, or UI), Astra owns taste and creative direction directly. Prefer a single lead when creative cohesion is the main task and delegation would fragment it. Use a worker only for a bounded, clearly specified implementation or verification task.

- Before assigning assets, inspect references or existing renders and choose a coherent silhouette, proportions, palette, materials, lighting, composition, and target device. Write a compact visual brief with concrete acceptance examples; avoid sending workers a list of effects without a design goal.
- Sol implements the assets/code against that brief. Luna measures technical quality, paths, render budgets and regressions, not artistic merit. Do not equate checklists or feature counts with a beautiful result.
- Astra personally inspects actual output at representative viewpoints and at the user's intended display sizes, including hero assets, scene depth, edge cases and readability. Compare before/after under similar conditions. If the result is weak, choose the highest-impact change and give one precise refinement brief; keep the prior version if the revision is worse.
- Keep functional test scores separate from visual judgments, label approximation versus native rendering, and distinguish mocked renders from live user-device evidence. User feedback overrides subjective preferences; do not claim a visual win or cost saving without evidence.

## Benchmark evidence (not a promise)

The [published racing benchmark](https://github.com/jj-171717/astra-team/blob/main/stormline-benchmark.md) used GPT-6.2-Astra as the lead in both arms. Team used GPT-6.2-Sol and GPT-6-Luna workers. A previous 2D experiment passed 13/13 shared logic checks in both arms; the 3D experiment passed the 20-gate functional checklist in both arms, but human feedback preferred the solo graphics. These are small, task-specific results; they motivate the creative lead gate, not a general model ranking or savings claim. GPT-6.3-Astra could not launch on the test account (unsupported model), so a 6.3 comparison remains unrun. Never blend outcomes from different lead models or count a rejected launch as a result.

## Specialist orchestration and feedback loop

Astra is MAIN: maintain a compact task graph with IDs, dependencies, owners, scope, acceptance checks, status and evidence. Dispatch ready tasks only. Specialists are assignments on existing native roles, not additional models.

| Specialist | Owner | Deliverable |
| --- | --- | --- |
| Planner / architect | Astra | Task graph and acceptance gates |
| Researcher | astra-team-luna | Facts and source references |
| Developer / debugger | astra-team-sol | Scoped patch and regression checks |
| QA | astra-team-luna for routine checks; astra-team-sol for behavioral checks | Actual test evidence |
| Independent reviewer / defensive security reviewer | astra-team-review | Correctness, permissions, dependencies and regressions |
| Integrator / learning owner | Astra | Acceptance and reusable lessons |

Lifecycle: plan → delegate → implement → test → fix → independently verify when warranted → integrate → learn. Each worker returns task ID, changed files, commands/results, blockers and next recommendation. MAIN updates the task graph on each handoff; failed checks reopen the task and block acceptance. Preserve existing concurrency and escalation limits; do not spawn every specialist for every task. Independent review must use a different worker from the author. Test real entry points after major changes where available; distinguish static checks from live tests.

### Shared learning and coding discipline

Maintain a compact project-local handoff and lessons record following existing project conventions. Record verified reusable lessons, evidence and applicability; distinguish hypotheses from proven rules. MAIN reads existing guidance before work and applies authorized skill improvements after meaningful findings. Never expose private project data or secrets in public skills. Preserve DRY, descriptive function and variable names that tell the logical story, and simple comments for non-obvious logic. For projects adopting the user's 15-line function rule, exclude standalone curly braces and do not sacrifice readability or correctness. Respect stricter project guidance.

This is instruction-driven orchestration, not a persistent agent service. Report unavailable native roles, unrun tests and unresolved blockers explicitly. No offensive operations, permission expansion or unauthorized publication.
