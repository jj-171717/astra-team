# Astra Team vs No Team: one-prompt 3D racing rematch

December 25–26, 2026 · Independent fresh builds · GPT-6.2-Astra

## Play the latest games

[Public playable comparison](https://jj-171717.github.io/astra-team/) · [A — Team](https://jj-171717.github.io/astra-team/master-a-team.html) · [B — Solo](https://jj-171717.github.io/astra-team/master-b-solo.html)

| | A — **Astra Team** | B — **Single agent (No Team)** |
|---|---|---|
| Game | **Corsa Litoranea: Costa di Mirto** | **Porto Aurelia** |
| Visual identifier | Gold sports car, coastal village, lighthouse | Teal sports car, olive groves, aqueduct |
| Lead | GPT-6.2-Astra (medium) | GPT-6.2-Astra (medium) |
| Workers | GPT-6.2-Sol, GPT-6-Luna | None |
| Functional QA | **100/100 (20/20)** | **100/100 (20/20)** |
| Scripted-input completion | First, 31.477 s | First, 35.13 s |
| Renderer | Perspective Canvas geometry, painter sorting | WebGL 1 shaders; depth-buffered software fallback |
| Owner's graphics preference | **Preferred** | Not preferred in latest comparison |

The project owner preferred Solo graphics in the previous round, then preferred Team graphics in this latest fresh rematch. This is one person's subjective judgment, not a population-wide finding or proof that the skill alone caused the change. Track lengths and opponent difficulty differ, so race times cannot be compared head-to-head.

## Actual game-rendered images

### A — Astra Team
![A: Team Corsa Litoranea live scene](master-a-team.png)

### B — No Team
![B: Solo Porto Aurelia live scene, software renderer](master-b-solo.png)

Mobile scene captures (HUD excluded): [Team portrait](master-a-team-portrait.png) · [Solo portrait](master-b-solo-portrait.png). These are actual native scene renders, not concept art. Browser layout was checked separately.

## Experiment design

Both leads received the same [1,131-word master prompt](master-racing-brief.md), SHA-256 `59fc004aac79c621b5e9b841b84c7fa7c6cd2eb8921ecf25f2eef774711ec13c`, from scratch in isolated directories. Both used the same lead model and medium reasoning. Neither saw the other arm or previous game assets. The evaluator did not edit either game or send corrective prompts during the run.

Only A received the updated Astra Team skill. Astra personally directed the art, implemented the renderer and reviewed actual before/after raster output. Sol owned scoped implementation and Luna independently checked mechanical and render evidence. B completed its game without delegation. The owner was initially offered A/B without workflow labels, then asked which was Team before confirming preference; this is not a rigorously blinded final vote.

The common brief included nine environment modeling rules, ten visible racing-visual rules, and the same 20 functional gates. Unsupported physical techniques were disclosed; neither game used genuine photoscans, real PBR material systems, true cascaded shadow mapping, refraction or volumetric ray marching. Solo implemented more advanced genuine WebGL rendering; Team was visually preferred despite its simpler renderer.

## Fixed functional gates

| Gate | A — Team | B — Solo |
|---|---|---|
| 1 Syntax and local assets | PASS | PASS |
| 2 Normal new game start | PASS | PASS |
| 3 Stable countdown | PASS | PASS |
| 4 Automatic acceleration | PASS | PASS |
| 5 Steering both directions | PASS | PASS |
| 6 Braking | PASS | PASS |
| 7 Boost and recharge | PASS | PASS |
| 8 Shoulder penalty and bounds | PASS | PASS |
| 9 Collision and separation | PASS | PASS |
| 10 Three moving AI rivals | PASS | PASS |
| 11 Lap seam | PASS | PASS |
| 12 Results, position and time | PASS | PASS |
| 13 Pause and resume | PASS | PASS |
| 14 Restart/reset | PASS | PASS |
| 15 Keyboard | PASS | PASS |
| 16 Pointer hold/release/cancel/multiple pointers | PASS | PASS |
| 17 Actual browser responsive fit and controls | PASS | PASS |
| 18 Finite native geometry/rendering | PASS | PASS |
| 19 Final regression | PASS | PASS |
| 20 Full two-lap race through normal inputs | PASS | PASS |

Each builder independently passed 19/20 gates offline; the evaluator passed gate 17 in an actual browser at 390×740, 568×320 and 1280×720. Start, moving HUD, all four driving controls, and pause were reachable and operated at every size. Other checks use deterministic simulation, native rasterization and mocked UI handlers where appropriate. 100/100 means these limited gates passed, not bug-free software, physical-device performance or guaranteed player satisfaction.

## Reproduce

[Download original frozen source, test scripts and evidence](master-racing-source.zip). The two public HTML demos inline the original scripts/styles for convenient offline play; the ZIP includes the unchanged multi-file originals.

- A manifest SHA-256: `ae38b8d563fa7f227202c194a3a4f1b6f78ab380797c377b6fd9dfb06575c390`
- B manifest SHA-256: `6a32e97e8e01533807f0c9e6b5b0cf64d51125cb57919d1c8217aee20a97f601`

Each arm includes its README and checksum manifest. Check with `sha256sum -c BUILD.sha256` within the arm directory. Native raster and Mesa EGL/GLES tests have optional development-only dependencies. Actual GPU/phone performance and cost or token savings were not measured. GPT-6.3-Astra was attempted but unavailable to the runtime; no results for that model or Claude are claimed.

## Earlier comparison

The [previous racing benchmark](racing-pro-benchmark.md) is archived for transparency: both builds passed the same functional checklist, but the owner preferred Solo graphics. That observation motivated the lead-owned creative-direction rule in both Astra Team and Opus Team. The rematch is a useful result, not enough evidence to guarantee that delegation always improves output.
