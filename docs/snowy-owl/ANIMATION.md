# Polaris intro films

Three silent films can play before the quote: [the moon](#the-moon-film) and [the incense](#the-incense-film), in turn, and very rarely [the launch](#the-launch-film). All are code in [index.html](../../index.html), drawn from elapsed seconds: the launch from paths, the moon and the incense from small paintings kept in the same file. The incense film took the place of a coffee film (23 to 27 Dec), whose code and notes are in the repo's history, and lends the moon film its valley. There is no player to maintain.

The moon and the incense film take turns, and every 40th time on a device the launch plays (`introScene`, `INTRO_RARE`). All end with one star above the quote, so everything after `release` is shared: `lfWrite`, the words, the name under them.

## The launch film

The editable source is the **launch film** block. Start with `LF_CUES` for timing and `LF_ART` for appearance.

![Twelve frames from the launch with timestamps](flight.jpg)

### Brief for the next animator

Keep the pilot recognizable through the white feather brows, seven crown marks and gold eyes. Show only the head inside the round window. Preserve the [full suit](README.md#flight-suit-and-vehicle) for scenes outside the cockpit.

Keep a single, unlettered Saturn V with black roll markings, no flag and no separation. The centerline stays vertical until the fall. Show the jump to hyperspeed while the camera is still on the owl. Keep the brightest streaks outside the eyes. From there it runs straight into the black hole with no pause: the rocket is already wrapped in light when the camera pulls back, space is wound up around the hole, and the same current draws in the light, the rocket and its wake, nose first and faster all the way. The hole closes to one point, and the burst floods the whole screen. The light gathers back into one star above the quote. Who said it comes up under the words once they are written.

### Timing sheet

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

### Editing map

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

For a longer close-up, move `pullBack`, `wide` and all subsequent cues later by the same amount. Leave `fast` in place. Keep `dive` 0.51 seconds after `pullBack`: that is when the nose clears the hole's edge, and earlier the tower would jump behind it. Each film's `lead` moves the page star and quote with its `release`. Keep motion a function of time so replay, resizing and dropped frames all land on the same pose.

## The incense film

![Twelve frames from the incense film with timestamps](incense.jpg)

The editable source is the **incense film** block (`wc…`, `WC_…`) and the **brush and ink** block above it (`ink…`), which draws the figure and the burner. It lasts 7.5 seconds, and everything comes to rest at 10.8.

### Brief for the next animator

An old Chinese landscape on silk: ink, stone blue, stone green, and mist where the silk is left bare. One figure in it is drawn like an anime key frame: thin ink lines that swell and taper, flat colour, sharp shadows. The student has their back to us, so it can be anyone; never add a face. It is calm all the way: slow starts, soft stops, nothing flashes.

What is asked for goes up as smoke, and comes back as light. The six stars are Wenchang's (文昌), the old Chinese stars of learning and writing, in the half-moon the old charts give them. The character on the burner is 文, writing.

### Timing sheet

| Cue in `WC_CUES` | Time | Action |
| --- | ---: | --- |
| Start | 0.00 | Dark until the paintings are ready, then up in 0.9 seconds. |
| `ember` | 0.30 | The three sticks are lit, one after the other. |
| `smoke` | 0.90 | The smoke sets out. The camera has begun to draw back, until `wide` (5.0). |
| `line` | 2.60 | The quote goes in, unseen. The star's place is final from here, and the picture glides to it until 3.8. |
| `lamps`, `color` | 3.00 | The pavilion lights up, ground floor first. Day begins, far mountains first. |
| (first star) | about 4 | The smoke reaches the first star. The student looks up while the stars wake. |
| `last` | 6.10 | The sixth star is awake. |
| `fall` | 6.30 | Each star sends its light down. |
| `release` | 7.50 | The six lights meet in the page star. 0.25 seconds later the light starts writing the quote. |
| `rest` | 10.80 | Everything stands still. From here nothing is drawn any more. |

### How it was painted

[incense-art.html](incense-art.html) is the painter: open it in a browser and it paints all eleven sheets. No picture was used. A mountain is stones heaped from the summit down, each dark at its head and pale at its foot, with washes, clefts, dry strokes and a broken outline, all from one tapered stroke (`brush`). The sheets are kept by day, as WebP; the moon film uses all but `hall0` too. **Each is there twice** (29 Dec, the owner's request: the scenes looked blurry on the laptop): small in `index.html`, for a phone and as a reserve, and 1.7 times as large in `intro/`, for any screen over 500 px (`INK_BIG` in `inkLoad`). Mist is only small: it's soft anyway. After repainting one, change both: `#1700` after the painter's address paints the large ones, stored at quality 82, alpha 90. `wcLoad` multiplies them by one blue (`WC_NIGHT`) for the night, and the film fades from one to the other.

### Editing map

| Change | Where to edit | What to preserve |
| --- | --- | --- |
| Where things stand | `wcLayout` | All of it follows from the screen's shape, the star and how far down the words reach. |
| The way of the smoke | `by` and `depth` in `wcRoute` | One line, one speed. `far` is 0 on a phone, where it climbs at once. On a tall screen, check 2.4 to 3.2 seconds for kinks. |
| The smoke itself | `wcSmoke` | 24 threads around one line. It turns gold before the first star. |
| The student | `INK_FIG`, `INK_DAY`, `inkStudent` | Seen from behind. `up` leans the head back. |
| The burner | `inkPot`, `inkBurner`, `INK_STICKS` | The sticks' tips are where the smoke starts (`ember` in `wcLayout`). |
| Night and day | `WC_NIGHT`, the sky colours in `wcPaint` | Under long words the sunrise stays lower (`low`), so they stay easy to read. |
| A painting | `WC_ART`, `WC_AT` (its corner and size) | Keep all eleven under 160 KB together. The large ones in `intro/` have the same corners. |
| Speed on slow devices | `inkDraw` | As in the moon film. The silk (`f.over`) goes on afterwards, at full size. |
| No stops while it moves | `f.first`, `inkRehearse` | As in the moon film. |

## The moon film

![Twelve frames from the moon film with timestamps](moon.jpg)

The editable source is the **moon film** block (`mn…`, `MN_…`), with the **brush and ink** block (`ink…`), which it shares with the incense film. It lasts 6.9 seconds, and everything comes to rest at 10.2. It was painted again on 27 Dec, "to match the style" of the incense film; the Baroque one with the owl (25 to 27 Dec) is in the repo's history.

### Brief for the next animator

The incense film's valley on another night: ink, stone blue, stone green, bare mist. The clouds are the curled ones of old Chinese scrolls: scalloped heads, thin ink lines that hook inward, feet that dissolve into mist, long trailing tails. They open slowly, and the light arrives in order: the edges of the clouds, the moon, the clouds themselves, the valley, the star. The moon was there all along; that is the point of the film, so it stays above the words. Warm only in the moon, the rims of the clouds and the pavilion's windows, where someone is still awake. No figure and no owl: the owner took him out, because the painted owl looks foreign in this hand.

### Timing sheet

| Cue in `MN_CUES` | Time | Action |
| --- | ---: | --- |
| Start | 0.00 | Dark until the paintings are ready, then up in 0.7 seconds. A dull glow behind the clouds. |
| `part` | 0.30 | The clouds begin to move, too slowly to notice. The camera draws back a little until 6.7. |
| `edge` | 1.00 | Their edges catch the light, the ones near the moon first. The moon's first piece shows at about 2.2. |
| `line` | 4.05 | The quote goes in, unseen. The star's place is final from here, and the picture glides to it until 5.25. |
| `clear` | 4.60 | The moon is free. One breath of light. |
| `rise` | 4.90 | It climbs to its place above the star. |
| `fall` | 5.80 | One spark leaves the moon for the page star, on a thread of light. |
| `release` | 6.90 | It meets the star. 0.25 seconds later the light starts writing the quote. |
| `rest` | 10.20 | Everything stands still. From here nothing is drawn any more. |

### How it was painted

[moon-art.html](moon-art.html) is the painter: open it in a browser and it paints the three clouds and the moon. No picture was used. A cloud is a bank of heads, each a ring of scallops with a lit rim, a shaded side and one ink stroke per scallop. Each is stored in two lights: in full moonlight, and with only its edges lit; and, as in the incense film, small in the page and large in `intro/` (`#1700`; the edge ones at quality 80). `mnFade` dissolves its foot in the page, because soft edges come out in steps when they are stored small. `inkTint` darkens the first one for the night, and the film fades from one to the next. Twelve clouds are these three, at different sizes and turned to face the moon. The mountains, mist, terrace and pavilion are the incense film's own paintings (`WC_ART`), tinted for this night.

### Editing map

| Change | Where to edit | What to preserve |
| --- | --- | --- |
| The clouds' places and ways | `MN_SKY` | They cover the whole moon at the start, on every screen shape, and rest beside the words. On a phone, those behind the words thin out. |
| Speed of the clouds | `part`, `clear`; `mnDrift` | From standstill to one steady speed and gently back. |
| Night and moonlight | `MN_NIGHT`, `MN_LIT`, the sky colours in `mnPaint` | Under long words the pale horizon stays lower (`low`), so they stay easy to read. |
| Where the moon ends | `room`, `r1` and `y1` in `mnLayout` | It uses the space above the star, so it never touches the star or the words. |
| The ground | `w` in `mnLayout` | Smaller on nearly square screens, so that the words stay clear of the pavilion. Long words push the ground down. |
| A painting | `MN_ART`, `MN_AT` (its corner and size) | Keep all seven under 160 KB together. The large ones in `intro/` have the same corners. |
| No stops while it moves | `f.first`, `inkRehearse` | A browser stops for a moment the first time it draws the paintings or draws in a new way. These moments are painted unseen while the screen is still dark. |
| Speed on slow devices | `inkDraw` | After four slow frames it paints smaller, and full size again at rest. |

## Review before committing

Use the [handbook checks](../../POLARIS-HANDBOOK.md#10-changing-polaris-safely) and synthetic data. Tap **Polaris** to play the intro; the handbook says how to call up the other two. Inspect portrait and landscape, short and long quotes, and a translated saying. In the launch film, verify that the rocket goes in at the hole's edge and never shows over the hole, that nothing stands still between the close-up and the burst, and that the light returns before the words show. In the incense film, check that the smoke runs without kinks on a tall screen, that the six stars stand over the page's star, and that long words stay easy to read. In the moon film, check that the clouds hide the moon at the start and that it touches neither the star nor the words at the end. Try tap and keyboard dismissal. With reduced motion enabled the words and still sky should appear immediately.

The last frame of each storyboard illustrates the page text with a sample saying. Use the running app to check actual wrapping. Keep this sheet and [the handbook](../../POLARIS-HANDBOOK.md#flight-sequence) in sync with any timing changes.
