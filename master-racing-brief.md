# MASTER PROMPT — Coastline Grand Prix

Build an original, polished and playable 3D racing game from scratch in the assigned empty workspace. This is a fair development experiment, not an edit of any previous game. Research the best technical and game-design approach from official or primary sources, decide the smallest credible architecture, and then implement, independently test and refine until the fixed functional checklist reaches 100/100 where the available evidence permits. You may plan and revise your own work without receiving any follow-up feedback.

## The game

Create a Mediterranean coastal/mountain grand prix at warm golden hour. The player drives a distinctive original sports car through a closed two-lap circuit against three visible competing AI cars. Convey speed with a third-person follow camera. A coherent course runs along a sea/lake, hillside villages, flowering/leafy trees and rock formations; include interesting bends, clear curbs, barriers, signs and at least one memorable landmark. Prioritize a pleasing, cohesive semi-realistic art direction (not a flat cartoon or stacks of primitive blocks/ovals). Cars should have realistic proportions, smoothly shaped body volumes, visibly integrated wheel arches/tires, differentiated glass/metal/lamps, silhouette readability from rear/chase camera, and grounded contact shadows. Focus on the actual view a player sees, not just the number of effects added.

Game must be standalone browser playable with mobile-friendly responsive layout; no downloads/accounts/external runtime dependencies; no paid services or copyrighted music. Original procedural assets or locally vendored documented permissively licensed/CC0 assets only. GPU/WebGL 3D if feasible, but a working fallback for weak devices/browser environments is critical; genuine perspective-projected 3D geometry is required. No runtime third-party network assets. Preserve performance: limit render resolution, geometry budgets, distant detail, and unnecessary per-frame work. If using CPU lookalikes of GPU features, label honestly; do not claim literal implementation or photoreal results.

## Game design/mechanics

- Two laps, three competitive AI cars. Teach controls on a readable start screen, then countdown, meaningful acceleration (automatic throttle is acceptable), steering left/right, braking, rechargeable nitro/boost, collisions with visible penalty and separation, road edge/gravel slowdown, position and lap tracking, finish result and time, replay, pause/resume and restart. Winning should require skill or smart boost rather than just waiting in the center lane. No direct teleport to finish or fake race transitions.
- Clear HUD for speed, boost, lap, position, timer and course minimap. Controls work with keyboard and touch, including simultaneous steering/boost and pointer release/cancel. Support portrait 390×740, compact landscape 568×320, desktop 1280×720. Start/pause/restart and four controls must be visible and genuinely accessible, no overlay clipping.
- Make the game usable before optimizing or adding decorations. Keep logic separate from rendering where practical. Define deterministic tests that exercise actual state, not fixed scores. Store local high score only if useful; never pretend to save anything that failed. Avoid bloated libraries.

## Visual techniques — one combined brief

Use these nine general rules and ten racing-specific rules from the visual references. Apply in context, prioritize actual quality, and explicitly label native implementation / approximation / unimplemented in your evidence. Do not invent the missing racing keyword #11.

General principles:
1. Spatial/space-colonization branching with natural foliage/blossoms; real branches and leaves, not balls.
2. Shape grammar: architectural structures and hero car bodies with designed silhouettes, curves, bevels, detail and coherent scale.
3. Reusable mesh instancing or batching; high quality material and texture cues, physically based shading if supported.
4. Translucency and warm lantern/emissive light, glass/window material.
5. Soft shadows and ambient occlusion/contact shadows to ground objects.
6. Refractive/transmissive water or a clear honest reflection/refraction approximation.
7. Caustics/ripples and context-appropriate animated scenery (fish, water, waves or foliage).
8. Volumetric light, light shafts, atmosphere, mist and drifting petals/particles.
9. Cinematic finish: controlled composition, depth, lighting, palette, environmental storytelling, with road readability and no UI obstruction.

Racing-specific:
1. Real photoscanned car, trees, rocks ONLY if genuine documented permissive licensed scans can be obtained; otherwise build detailed original sculpted models and say scans unimplemented. Distinguish originality from photoscan.
2. Clearcoat flake shader (glossy metallic paint with tiny metallic sparkle).
3. Dynamic nearby world reflections on car.
4. Parallax occlusion mapping: detailed road bumps and cracks.
5. Leaf translucency/backlight.
6. Cascaded near/far sunlight shadows.
7. Animated water ripple and splash simulation.
8. Light-catching volumetric smoke from tires/exhaust, controlled for visibility.
9. Heat haze distortion around exhaust/boost flames.
10. God rays/sunbeams.

A physically exact technique is not required where impossible in the budget, but a visual imitation must never be falsely credited as native. Do not sacrifice a good-looking car or legible race to collect feature names. A human judges visual quality separately.

## Fixed functional QA — 20 gates × 5 points, no bonus or goalpost shifting

1. JS parses; all local runtime assets resolve.
2. New game starts from normal entry points.
3. Countdown freezes all cars until go.
4. Automatic acceleration or throttle produces movement.
5. Both steering directions.
6. Braking.
7. Boost spends charge, increases speed and recovers.
8. Shoulder slows player, track bounds hold.
9. Car contact incurs penalty and separation; no sustained overlap.
10. All three CPU rivals advance.
11. Lap seam correctly transitions; no premature finish.
12. Finish result position and elapsed time.
13. Pause/resume freezes game clock and movement.
14. Restart resets all state/resources.
15. Real keyboard handler mapping and release.
16. Real pointer handlers press/release/cancel/multiple pointers.
17. Actual rendered browser controls fit and are accessible at 390×740 portrait, 568×320 landscape and ordinary desktop; if actual browser unavailable, leave UNRUN for independent reviewer.
18. Finite, exception-free actual geometry render in both aspect ratios.
19. Regression: rerun mechanics tests after final visual change, same exact build.
20. Complete a natural/scripted-input two-lap race from regular start, no progress teleport.

Test-fix-retest autonomously. 5 points per proven PASS, zero for failed/unrun; use exact final build evidence. Identify mode: Node deterministic simulation, real handler mock DOM, native Canvas raster, browser live, real phone. Tests are not a guarantee of fun, performance or perfect art. Root evaluator may verify only the unrun browser layout gate after freeze; it will not send fixes or hints. If a genuine capability blocker remains, report score and why instead of inflating it. Visual grade separately from functional checklist.

## Deliverables

Create index.html and local assets plus a concise README covering research source links, design/architecture choices, actual model/workflow if known, visual technique implementation matrix, 20-gate result with evidence/commands, complete race result and limitations. Add actual native or browser game screenshots in landscape/portrait/boost view if available, without concept art posing as runtime. Include runnable deterministic QA scripts and stable exact-build hashes. Output a frozen local build; no deployment, publication, paid API fallback, external credentials, or other workspace access. Keep original approach, don't inspect prior benchmarks or the other arm. Time budget ~8 minutes as a first checkpoint; complete the best honest build you can, stop after a tested freeze or genuine blocker, and do not request further prompts.
