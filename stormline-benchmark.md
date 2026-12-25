# Stormline Salvage — Astra Team A/B benchmark

**Date:** December 25, 2026. **Single paired development trial**, not a statistically conclusive model benchmark.

Two independently created versions of a 2D browser game: steer the airship, catch salvage for 10 points, dodge lightning, survive 60 seconds. Both arms had the same written brief, technologies, no external assets, no paid services and a 5-minute maximum budget. They could not read one another's work. The native CLI failed to initialize in the cloud sandbox, and explicit GPT-6.3-Astra launches were rejected by the current account. The user authorized a fallback; both actual lead agents ran GPT-6.2-Astra at medium reasoning. The team arm used the Astra Team v1.1 routing rules with model-selectable collaboration agents rather than a native CLI skill runtime. This is an evaluation of that workflow, not proof of native CLI loading.

| Measure | A: solo | B: team |
|---|---:|---:|
| Lead | GPT-6.2-Astra | GPT-6.2-Astra |
| Workers | none | GPT-6.2-Sol implementation; GPT-6-Luna QA |
| Approximate build + internal test time | 82 seconds | 132 seconds |
| HTML file size | 12,403 bytes | 18,724 bytes |
| Common simulated logic checks | 13/13 | 13/13 |
| Simulated rounds | 12 | 12 |
| Both endings reached (time/damage) | yes | yes |
| Actual desktop browser start, steering, pause/resume | pass | pass |
| Actual browser score and damage | observed | observed |
| 392×740 portrait browser layout and on-screen pointer steering | pass | pass |
| Actual physical phone touch | not tested | not tested |
| Per-arm tokens or subscription usage | unavailable | unavailable |

## Quality judgment
Both games worked. The team build has a richer dusk-purple sky, more legible color contrast between gold loot and pink lightning, a more detailed airship, a compact HUD with hull pips, labeled left/right controls and a deliberate portrait camera. I prefer it visually. The solo build is still polished and playable, with a larger field and simpler artwork; its build was about 50 seconds faster. The team build took about 61% longer and its file is about 51% larger. A larger file is not inherently better or worse. For a small game, the solo route won on speed and tied on the common logic gates. The team route won on subjective polish and independent QA; this trial does not establish a lower token cost or general superiority. Timing was reported by the agents, not an identical automated usage logger, and the sample is one pair. No API billing comparison was possible.

## Reproduce
Download [stormline-benchmark.zip](stormline-benchmark.zip) and extract it first.

Open `solo.html` and `team.html` in a desktop browser. Both are entirely standalone. Use arrows or A/D on desktop; hold the on-screen steer buttons on a phone. To repeat the identical logic checks:

```sh
node common-test.cjs solo.html
node common-test.cjs team.html
```

The harness executes each actual inline JavaScript program in a deterministic Node VM with a simulated DOM, Canvas and requestAnimationFrame clock. It verifies the 13 named checks and records 12 natural simulated rounds. It does not edit the game, fake its score, verify browser CSS, or simulate a physical phone. Browser spot checks were performed separately in the real cloud browser at desktop and 392×740 portrait frames; both earned 10+ points and took hull damage, and team game-over/restart was also observed. The simulated tests verified both game-over modes and restart for both. See the included JSON results for the exact common checks.

## Reproducibility
- A solo HTML SHA-256: `d7e876428abbbac4a6324dca22a65b01e47738d52f132e23b037905309629a9d`
- B team HTML SHA-256: `4e7434187d02043aa2ea95dc3359ae018f86c716c261d4598d378cf1870023e0`
- Shared prompt: `brief.txt` in the archive.
- Same source research: [MDN Canvas animation](https://developer.mozilla.org/en-US/docs/Web/API/Canvas_API/Tutorial/Basic_animations), [requestAnimationFrame](https://developer.mozilla.org/en-US/docs/Web/API/Window/requestAnimationFrame), and [Codex subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents).
- Team playbook: [Astra Team](https://github.com/jj-171717/astra-team).

No personal account logs, credentials, or unrelated project files are included.
