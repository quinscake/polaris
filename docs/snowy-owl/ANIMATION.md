# Polaris launch animation

The editable source is the **launch film** block in [index.html](../../index.html). Start with `LF_CUES` for timing and `LF_ART` for appearance. The app draws each frame from paths and elapsed seconds. There is no media asset to replace or player to maintain.

![Twelve frames from the launch with timestamps](flight.jpg)

## Brief for the next animator

Keep the pilot recognizable through the white feather brows, seven crown marks and gold eyes. Show only the head inside the round window. Preserve the [full suit](README.md#flight-suit-and-vehicle) for scenes outside the cockpit.

Keep a single, unlettered Saturn V with black roll markings, no flag and no separation. The centerline stays vertical until the fall. Show the jump to hyperspeed while the camera is still on the owl. Keep the brightest streaks outside the eyes. From there it runs straight into the black hole with no pause: the rocket is already wrapped in light when the camera pulls back, space is wound up around the hole, and the same current draws in the light, the rocket and its wake, nose first and faster all the way. The hole closes to one point, and the burst floods the whole screen. The light gathers back into one star above the quote. Who said it comes up under the words once they are written.

## Timing sheet

All times are seconds after playback begins. The storyboard shows selected frames. The code sets the exact timings.

| Cue in `LF_CUES` | Time | Action |
| --- | ---: | --- |
| Start | 0.00 | Eyes check three lamps, blink, then settle forward. |
| `reveal` | 1.61 | Pull back through the window toward the launch pad. |
| `ignite`, `lift` | 2.75, 3.15 | Light the engines, then raise the stack. |
| `approach`, `face` | 5.42, 6.28 | Return to the window as the owl looks up. |
| `accelerate`, `fast` | 6.16, 7.16 | Speed builds across the glass. The camera is still close at full speed. |
| `pullBack`, `wide` | 7.46, 8.16 | The camera pulls back. The hole comes down into view ahead of the nose, with the light already winding around it. |
| `dive` | 7.97 | The nose clears the hole's edge and the fall begins. The nose is in at 8.4, the engines at 9.2. |
| `swallowed` | 9.34 | The rocket is in. The hole closes and pulls the rest of the light after it. |
| `burst` | 9.58 | One point of light, then the whole screen: full by 9.7, opening from the middle at 9.9, clear by 10.6. |
| `reverse` | 10.72 | The dust turns and runs back. |
| `release` | 11.54 | Meet the page star. 0.25 seconds later the light starts writing the quote, one word at a time, over about 1.6 seconds. |

## Editing map

| Change | Where to edit | What to preserve |
| --- | --- | --- |
| Gaze, blink, lamps | `lfPilot` calls `owlHead` directly | Keep the torso, boots and collar out of the window. |
| Camera moves | `close`, `retreat` and `lfGlide` in `lfDraw` | The camera zooms in log scale. Pull-backs from the window start gently and the push-in settles gently, so the close end never jumps. The access arm swings away in the wide shot. |
| Speed | `lfPhase`, `lfTunnel`, `lfStream` | `fast` precedes `pullBack`. The face stays clear of radial trails. The light never slows on the way in. |
| Rocket silhouette | `LF_HULL`, `lfHull`, `lfBand`, `lfRocket` | Draw one half-profile in engine-skirt units, then mirror it. |
| Whirlpool | `lfHoleAt`, `lfArm`, `lfStream` | One set of spirals for everything. The arms, the light, the rocket and its wake must all follow `lfArm`, or something starts to drift on its own. |
| Fall and stretch | `lfFallen`, `lfPhoto` | The rocket is one picture drawn in 64 slices, each at its own distance (`dist`) and width (`thin`), so nose, bands, window and tower move together. |
| Hole | `lfHole` | Draw the far disk first, then the rocket, then the shadow and the near disk over it. |
| Burst and return | `lfBurst`, `lfRays`, `skyPole` | One rise and one fall of brightness. It moves onto the measured page star while the screen is white. |
| Quote | `introQuote`, `introLine`, `introWords`, `lfWrite`, `.intro.is-lead .intro-q .w`, `.intro-by` | Keep source data, translated sayings and optional North Star text. Render the quote as page text. Each word arrives warm out of the star's glow and cools to the page colour; `lfWrite` moves a faint band of light down the lines in step. |

The fall is a drawing, not a simulation. Its idea comes from the river model of black holes, in which space itself runs into the hole and carries everything along ([Hamilton and Lisle, 2008](https://doi.org/10.1119/1.2830526)). In that model the river falls straight in, even for a turning hole; the spiral here is for looks. The rule is water running down a drain: a point at distance d0 falls to d, with d² = d0² − flow, so what goes in gets as much thinner as it gets longer. The stars behind are pushed outward by the lens equation of a point mass. The burst and the return are fiction.

The burst is one flash. Web guidelines allow at most three in a second ([WCAG 2.3.1](https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html)); keep it at one, with no flicker inside it. Reduced motion skips the film.

### Five adjustments

- `LF_ART.streaks` sets the number of radial trails in the close-up. Start at 156. Reduce this first if the close-up is slow on a phone.
- `LF_ART.stream` sets the number of light trails in the fall. Start at 216. Reduce this first if the fall is slow.
- `LF_ART.twist` sets how tightly space is wound. Start at 0.92. At 0 everything falls in straight lines.
- `LF_ART.shadow` sets how large the hole gets, as a fraction of the shorter screen side (in landscape, of 0.62 of the height). Start at 0.31.
- `LF_ART.y` sets how far down the screen the hole ends up and bursts. Start at 0.335 of the height.

For a longer close-up, move `pullBack`, `wide` and all subsequent cues later by the same amount. Leave `fast` in place. Keep `dive` 0.51 seconds after `pullBack`: that is when the nose clears the hole's edge, and earlier the tower would jump behind it. The derived `LF_LEAD` moves the page star and quote with `release`. Keep motion a function of time so replay, resizing and dropped frames all land on the same pose.

## Review before committing

Use the [handbook checks](../../POLARIS-HANDBOOK.md#10-changing-polaris-safely) and synthetic data. Tap **Polaris** to replay. Inspect portrait and landscape, short and long quotes, and a translated saying. Verify that the rocket goes in at the hole's edge and never shows over the hole, that nothing stands still between the close-up and the burst, and that the light returns before the words show. Try tap and keyboard dismissal. With reduced motion enabled the words and still sky should appear immediately.

The last storyboard frame illustrates the page text with a sample saying. Use the running app to check actual wrapping. Keep this sheet and [the handbook](../../POLARIS-HANDBOOK.md#flight-sequence) in sync with any timing changes.
