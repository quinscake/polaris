# Polaris launch animation

The editable source is the **launch film** block in [index.html](../../index.html). Start with `LF_CUES` for timing and `LF_ART` for appearance. The app draws each frame from paths and elapsed seconds. There is no media asset to replace or player to maintain.

![Twelve frames from the launch with timestamps](flight.jpg)

## Brief for the next animator

Keep the pilot recognizable through the white feather brows, seven crown marks and gold eyes. Show only the head inside the round window. Preserve the [full suit](README.md#flight-suit-and-vehicle) for scenes outside the cockpit.

Keep a single, unlettered Saturn V with black roll markings, no flag and no separation. The centerline stays vertical. Show the jump to hyperspeed while the camera is still on the owl. Keep the brightest streaks outside the eyes. The rocket stretches nose first into the black hole. Once the exhaust disappears, the rim bursts outward. The light gathers back into one star above the quote. Who said it comes up under the words once they are written.

## Timing sheet

All times are seconds after playback begins. The storyboard shows selected frames. The code sets the exact timings.

| Cue in `LF_CUES` | Time | Action |
| --- | ---: | --- |
| Start | 0.00 | Eyes check three lamps, blink, then settle forward. |
| `reveal` | 1.61 | Pull back through the window toward the launch pad. |
| `ignite`, `lift` | 2.75, 3.15 | Light the engines, then raise the stack. |
| `approach`, `face` | 5.42, 6.28 | Return to the window as the owl looks up. |
| `accelerate`, `fast` | 6.16, 7.16 | Speed builds across the glass. The camera is still close at full speed. |
| `pullBack`, `wide` | 7.54, 8.44 | Trade radial streaks for long parallel trails as the rocket comes back into view. |
| `arrival`, `dive` | 8.40, 9.20 | Grow the shadow ahead, then begin the pull. |
| `swallowed` | 10.45 | The last exhaust has crossed the lower rim. Hold briefly. |
| `burst`, `reverse` | 10.62, 11.16 | Launch a shock from the rim, then reverse the particles. |
| `release` | 11.94 | Meet the page star. 0.25 seconds later the light starts writing the quote, one word at a time, over about 1.6 seconds. |

## Editing map

| Change | Where to edit | What to preserve |
| --- | --- | --- |
| Gaze, blink, lamps | `lfPilot` calls `owlHead` directly | Keep the torso, boots and collar out of the window. |
| Camera moves | `close`, `retreat` and `lfGlide` in `lfDraw` | The camera zooms in log scale. Pull-backs from the window start gently and the push-in settles gently, so the close end never jumps. The access arm swings away in the wide shot. |
| Speed | `lfPhase`, `lfTunnel`, `lfHyperspeed` | `fast` precedes `pullBack`. The face stays clear of radial trails. |
| Rocket silhouette | `LF_HULL`, `lfHull`, `lfBand`, `lfRocket` | Draw one half-profile in engine-skirt units, then mirror it. |
| Stretch | `lfTideY`, `lfTideW` | Map the nose, hull, roll bands, window and escape tower together. |
| Infall | `lfDraw`, `lfHole` | Draw the far disk first. Clip the rocket at the disk midplane. Draw the shadow and near disk last. |
| Burst and return | `lfBurst`, `skyPole` | The outgoing ring starts at the rim. Return to the measured page star even when text wraps. |
| Quote | `introQuote`, `introLine`, `introWords`, `lfWrite`, `.intro.is-lead .intro-q .w`, `.intro-by` | Keep source data, translated sayings and optional North Star text. Render the quote as page text. Each word arrives warm out of the star's glow and cools to the page colour; `lfWrite` moves a faint band of light down the lines in step. |

The stretch is an artistic approximation of tidal forces. The nose gains more distance than the skirt, and the width falls as the local stretch increases. The explosion and reversal are a fictional transition.

### Four adjustments

- `LF_ART.streaks` sets the number of radial trails. Start at 156. Reduce this first if the close-up is slow on a phone.
- `LF_ART.stretch` sets peak deformation. Start at 0.84. Set it to 0 to compare the undistorted profile.
- `LF_ART.shadow` sets the initial shadow radius as a fraction of screen height. The smaller screen dimension limits it in portrait.
- `LF_ART.ring` sets the outgoing radius in hundredths of the shorter screen dimension. Start at 65.

For a longer close-up, move `pullBack`, `wide` and all subsequent cues later by the same amount. Leave `fast` in place. The derived `LF_LEAD` moves the page star and quote with `release`. Keep motion a function of time so replay, resizing and dropped frames all land on the same pose.

## Review before committing

Use the [handbook checks](../../POLARIS-HANDBOOK.md#10-changing-polaris-safely) and synthetic data. Tap **Polaris** to replay. Inspect portrait and landscape, short and long quotes, and a translated saying. Verify the stack disappears below the shadow without reappearing above it. Check that the light returns before the words show. Try tap and keyboard dismissal. With reduced motion enabled the words and still sky should appear immediately.

The last storyboard frame illustrates the page text with a sample saying. Use the running app to check actual wrapping. Keep this sheet and [the handbook](../../POLARIS-HANDBOOK.md#flight-sequence) in sync with any timing changes.
