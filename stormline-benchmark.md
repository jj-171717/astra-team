# Astra Team vs No Team: independent 3D racing benchmark

**December 25, 2026 · Replaces the earlier 2D game report.**

## Play the games

[Public playable comparison](https://jj-171717.github.io/astra-team/) · [No Team HTML](racer-solo.html) · [Team HTML](racer-team.html)

Both HTML files contain their own geometry, rendering, UI and simulation. The GitHub Pages comparison provides direct browser play; the HTML files may also be downloaded and opened offline.

| | No Team | Astra Team |
|---|---|---|
| Game | **Pelago GP: Cape Solara Pro** | **Cinder Run Pro** |
| Lead | GPT-6.2-Astra | GPT-6.2-Astra |
| Workflow | One developer, no worker agents | Astra Team skill; GPT-6.2-Sol implements, GPT-6-Luna tests/researches; Astra integrates |
| Core test evidence | 19/20 automated, 1 responsive browser gate | 19/20 automated, 1 responsive browser gate |
| Functional checklist | **100/100** | **100/100** |
| Full scripted-input simulation | 53.97s, P3 | 46.32s, P1 |
| Visual direction | Sunlit coastal town, procedural flowering trees, sculpted sports car | Volcanic lakeside rally, stronger cinematic lighting, improved rally-car geometry |

The simulated finish times are not head-to-head scores; tracks and AI differ. The quality score is a fixed test checklist, not a bug-free guarantee, a photorealism rating, or a measure of how much players enjoy the game.

## Actual renderer images

**No Team — Cape Solara Pro** (native Canvas game render; not concept art)

![No Team final runtime-rendered coastal race](racer-solo.png)

**Astra Team — Cinder Run Pro** (native Canvas game render; not concept art)

![Team final runtime-rendered volcanic race](racer-team.png)

**Team boost effect**

![Team final runtime-rendered boost](racer-team-boost.png)

## Experiment

Both builds received the same brief: create a genuine perspective 3D arcade racer with two laps, three CPU opponents, auto throttle, steering, braking, boost, collisions, HUD, pause/restart and mobile controls. Both leads used the same available model and separate source directories. GPT-6.3-Astra was attempted earlier but rejected by the account runtime; GPT-6.2-Astra was the authorized fallback. No Team did not delegate. Team routed work to actual Sol and Luna workers. No code was shared between arms. The first racing iteration received one equivalent external bug observation each; in the subsequent visual and final pro rounds the evaluator did not modify game code or send defect feedback. Each builder tested, fixed and froze its own version.

Both builders received the same nine prior environment-modeling rules and ten racing-specific rules from a reference demonstration; the eleventh keyword wasn't supplied. Prior versions were preserved.

## Twenty fixed gates, 5 points each

| Gate | No Team | Team |
|---|---|---|
| 1. JS syntax and local assets | PASS | PASS |
| 2. New game start | PASS | PASS |
| 3. Countdown holds cars | PASS | PASS |
| 4. Automatic acceleration | PASS | PASS |
| 5. Both steering directions | PASS | PASS |
| 6. Braking | PASS | PASS |
| 7. Boost and recharge | PASS | PASS |
| 8. Shoulder penalty and track bounds | PASS | PASS |
| 9. Contact separation and penalty | PASS | PASS |
| 10. Three CPU rivals advance | PASS | PASS |
| 11. Lap seam | PASS | PASS |
| 12. Finish, position and time | PASS | PASS |
| 13. Pause/resume freezes clock | PASS | PASS |
| 14. Restart/reset | PASS | PASS |
| 15. Keyboard | PASS | PASS |
| 16. Pointer hold/release/cancel/multiple pointers | PASS | PASS |
| 17. Real browser portrait and landscape controls | PASS | PASS |
| 18. Finite, exception-free geometry in both aspects | PASS | PASS |
| 19. Previous mechanics regression | PASS | PASS |
| 20. Full two-lap race through inputs, no progress teleport | PASS | PASS |

Gates 1–16 and 18–20 use deterministic Node simulation, native Canvas rasterization and real UI handlers in a mocked DOM where appropriate, not a claim of full human play. Gate 17 was checked independently in a real browser at 390×740 and 568×320: start, moving race HUD, left/right, brake, boost, pause, controls visible and operable. Hardware touch, frame rate on a real phone and long human play remain unverified.

## Racing realism techniques

| Reference keyword | No Team | Team |
|---|---|---|
| Photoscanned assets | Original detailed procedural car/tree/rock meshes; no scans | Original sculpted vehicle/tree/rock meshes; no scans |
| Clearcoat flakes | Directional gloss and metallic fleck approximation | Directional highlights and fleck approximation |
| Dynamic reflections | Nearby world colors sampled, approximate paint reflections | Animated environment tint and highlights, not a true cubemap |
| Parallax occlusion mapping | Projected road crack relief, no actual POM shader | Projected geometric crack relief, no actual POM shader |
| Leaf translucency | Approximated backlit leaf shading | Approximated foliage backlight |
| Cascaded shadow maps | Near/far projected shadows, no actual shadow-map cascades | Ground caster/contact shadows, no actual CSM |
| Ripple simulation | Animated water glints and splash/foam | Animated ripples/splashes |
| Volumetric smoke | Layered lit particle look, no ray-marched volume | Lit layered smoke plume, no ray-marched volume |
| Heat haze | Bounded scanline distortion near exhaust | Localized geometry/heat warp near flames |
| God rays | Soft projected sun shafts | Sunbeam/atmosphere approximation |

Both remain lightweight CPU-rendered stylized 3D games, not AAA graphics or photogrammetry. The skill did not magically make unsupported GPU techniques real.

## Conclusion

The Team arm offers more cohesive cinematic direction and a more demanding steering mechanic; the No Team arm's seeded spatial-colonization tree geometry is stronger and its mobile UI is straightforward. Both satisfied the functional checklist. In this single comparison, neither workflow is inherently better across all dimensions. The Team result actually used two lower-cost worker model roles, but no reliable per-arm token or API billing was measured; no claim of percentage cost savings is supported. A larger blind experiment with equal prompts, fixed budgets and multiple tasks would be needed for general claims. 
