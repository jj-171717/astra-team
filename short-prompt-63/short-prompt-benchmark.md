# Astra 6.3 short-prompt racing rematch — 2026-12-26

This is a new, open-ended two-arm trial; it is **not** the prior full-brief experiment. Two fresh, isolated cloud chats both returned admission metadata GPT-6.3-Astra, medium effort; both completed. No Lenovo use, root code edits or feedback. The team chat reported GPT-6-Luna and GPT-6.2-Sol worker roles (discovery, scoped physics and review); solo did not delegate. Neither child’s internal client independently exposed its lead ID; the parent creation receipt is the source of the lead attribution. No token cost claim.

## Exact shared game prompt

> Build an original, polished and playable 3D racing game from scratch in the assigned empty workspace. This is a fair development experiment, not an edit of any previous game. Research the best technical and game-design approach from official or primary sources, decide the smallest credible architecture, and then implement, independently test and refine until the fixed functional checklist reaches 100/100 where the available evidence permits. You may plan and revise your own work without receiving any follow-up feedback.

The prompt intentionally omitted the previously specified checklist and all visual/track/mechanic requirements. The Team received the updated Astra Team skill; Solo no skill/delegation. Each made its own design and testing decisions. Therefore Team's self-defined 100/100 and Solo's unscored assertions are not comparable to each other or the earlier 20-gate score.

## Test results

| | A — Team (Aurelia: Porto Sole) | B — Solo (Redline Mesa: Sun Cup) |
|---|---|---|
| Play | [A](a.html) | [B](b.html) |
| Course | Coastal, three laps, five rivals, 1.362 km | Desert, two laps, five rivals, 1.723 km |
| Lead | GPT-6.3-Astra medium | GPT-6.3-Astra medium |
| Workers | Reported GPT-6-Luna and GPT-6.2-Sol | None |
| Turn duration | 648 s (~10m48s) | 451 s (~7m31s) |
| Agent race result | P1, 73.71 s; scripted browser input/controlled clock | P1, 62.77 s; direct fixed-step simulation/scripted lane control |
| Agent evidence | Seven physics checks; saved best/replay; browser keyboard/emulated touch | Automated assertions passed, 3 simulated races, browser keyboard |
| Frozen HTML SHA-256 | 8d1307469c05673a7423e01b2b63e378e414974232115256671d6d0c2970a740 | 4f897ee68d6eca9a19f576a3ce456efac7df611de8e1058a0a0fc909830dd05e |

![A in race](a.jpg)
![B in race](b.png)

## Independent evaluator — equal post-freeze verification

Both HTML files were evaluated unchanged in Chromium SwiftShader. Both booted, loaded zero HTTP assets, had zero page errors, displayed Start, rendered a game scene, and opened pause. At 390×740 portrait and 568×320 landscape the four inspected touch controls (gas, left steer, brake, boost) and pause were visible, hit-testable and inside the viewport. Desktop uses keyboard rather than touch buttons. In a separate controlled animation-clock test with intermediate draws skipped, real keyboard and emulated touch handlers accelerated at 106 km/h (A) / 108 km/h (B); keyboard braking reduced both to zero. This demonstrates functional input under controlled timing, not physical phone performance or live FPS. The initial real wall-clock check did not reach movement before its short observation due to headless software rendering; do not infer FPS or full physical playability. The two race times are on different tracks, laps and automation modes, not a head-to-head speed comparison.

Team's visual presentation uses a coastal environment, stylized gradients, typography and HUD; Solo creates a desert race with a clearly visible pack and powerful contrasting palette. User preference remains open. Test coverage and delivery time do not establish graphical superiority or overall LLM performance.

Source and underlying evidence: [Team archive](team-source.zip), [Solo archive](solo-source.zip), [layout checks](results.json), [controlled input checks](controlled.json). Phones: [A](A-controlled-phone.png), [B](B-controlled-phone.png).


## Public hosting verification

[Play both frozen games on GitHub Pages](https://jj-171717.github.io/astra-team/short-prompt-63/). The public landing page and both game URLs loaded after deployment. Both need WebGL; the managed live browser has GPU/WebGL disabled. A displayed a clear WebGL 2 requirement; B displayed its title/menu but the renderer logged an error creating a WebGL context. This is separate from the successful SwiftShader browser tests above (with graphics support enabled). No fallback renderer exists in either frozen build; actual phone/device performance is not established. Open in a WebGL-capable browser to play.
